"""Reconcile held physical groups before measuring the competing generated texts."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from math import comb, fsum
import json
import numpy as np
from src.statistics.causal_generator_study import measure
from src.statistics.group_law_mixture import geometry, group_forecasts
from src.statistics.word_allocation import interval

VIEWS=("ZL_EVA","IT_EVA")
EXPECTED=((682,5000,43),(1575,12676,45))


def encode(x):
    return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()


def counts(lines,pages,stock,audit):
    stats=measure(lines,stock,audit)
    subs=adj=nadj=0
    prev=None;prev_page=None
    for seq,page in zip(lines,pages,strict=True):
        if audit:
            for x,y in combinations(seq,2):
                subs+=len(x)==len(y) and sum(a!=b for a,b in zip(x,y))==1
            if prev_page==page:
                adj+=sum(a==b for a in seq for b in prev)
        else:
            freq=Counter(seq)
            patterns=defaultdict(Counter)
            for w,n in freq.items():
                for i,c in enumerate(w):
                    patterns[(i,w[:i],w[i+1:])][c]+=n
            subs+=sum((sum(f.values())**2-sum(n*n for n in f.values()))//2 for f in patterns.values())
            if prev_page==page:
                last=Counter(prev);adj+=sum(n*last[w] for w,n in freq.items())
        if prev_page==page:nadj+=len(seq)*len(prev)
        prev,prev_page=seq,page
    u,r,i,t=stats["numer"];nw,npair,_,nl=stats["denom"]
    return dict(num=[u,r,subs,i,adj,t],den=[nw,npair,npair,npair,nadj,nl])


def rates(c):
    return np.array([n/d if d else 0. for n,d in zip(c["num"],c["den"],strict=True)])


def reconcile(p,e,split,folds,owned):
    assert p["source_role"]=="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE" and not p["protected_access"]
    assert p["raw_frames_preserved"] and p["original_MS_first_words_omitted"]
    assert e["role"]==("INVENTED_CAUSAL_GENERATION" if owned else "DERIVED_TRAIN_CAUSAL_GENERATION")
    data={}
    for v,expected in zip(VIEWS,EXPECTED,strict=True):
        rows=p["views"][v]["frames"]; ids=e["identities"][v]
        groups=defaultdict(list)
        assert rows==sorted(rows,key=lambda r:(r["page"],r["start"],r["locus"]))
        assert len({r["locus"] for r in rows})==len(rows)
        for r,(l,identity,span,wd) in zip(rows,ids,strict=True):
            words=r["text"].split(" ");g=r["group"]
            assert r["locus"]==l==identity["locus_id"] and r["page"]==l.rsplit(".",1)[0]
            assert r["start"]==identity["source_line_start"]
            assert r["fold"]==identity["fold"]==folds[g] and g==identity["folio_group"]
            assert identity["split"]==split[g]["split"]=="train" and r["page"] in split[g]["pages"]
            assert identity["view"]==v.split("_")[0]+"|strict-v1" and len(span)==64
            assert wd==sha256(encode(words)).hexdigest() and len(words)==len(r["source_word_indices"])
            assert min(r["source_word_indices"])>=1 and r["source_word_indices"]==sorted(set(r["source_word_indices"]))
            groups[g].append(r)
        assert (len(rows),sum(len(r["text"].split()) for r in rows),len(groups))==expected
        assert set(groups)==set(e["views"][v]["ledger"])==set(p["views"][v]["book"])
        for h,f in e["views"][v]["fits"].items():
            assert set(f["structure"])=={g for g in groups if folds[g] not in (int(h),(int(h)+1)%5)}
            assert set(f["held"])=={g for g in groups if folds[g]==int(h)}
            stock={w for g in f["structure"] for r in groups[g] for w in r["text"].split(" ")}
            assert len(stock)==f["training_stock"]
            for g in f["held"]:
                data[v,g]=(groups[g],stock)
    return data


def group_result(rows,stock,profile,edit,edits,fetch_page,audit):
    original=[r["text"].split(" ") for r in rows]
    pages=[r["page"] for r in rows]
    o=counts(original,pages,stock,audit)
    def check_profile(c,m):
        assert m==[c["den"][5],c["den"][0],c["num"][0],c["den"][1],c["num"][1],c["num"][2],c["den"][4],c["num"][4]]
    def check_edit(c,m):
        assert [c["num"][j] for j in (0,1,3,5)]==m["numer"]
        assert [c["den"][j] for j in (0,1,3,5)]==m["denom"]
    check_profile(o,profile["observed"]);check_edit(o,edit["observed"])
    scores=profile["words"]; positions=[(r["locus"],j,w) for r,s in zip(rows,original,strict=True) for j,w in enumerate(s)]
    for s,(loc,j,w) in zip(scores,positions,strict=True):
        assert (s["locus"],s["position"],s["width"],s["unfamiliar"])==(loc,j,len(w),w not in stock)
    es=edit["score"]["panels"]["ALL"];assert es["n"]==len(scores)
    forecast=group_forecasts(fsum(s["scores"][2] for s in scores),es["bits"][2],len(scores))
    draws={"PAGE":[],"EDIT":[]}
    for j,(a,b) in enumerate(zip(profile["generation"]["PAGE"],edit["generated"]["EDIT"],strict=True)):
        texts=fetch_page(j,a)
        assert sha256(encode(texts)+b"\n").hexdigest()==a["sha256"]
        seqs=[s.split(" ") for s in texts]
        for m,seq in (("PAGE",seqs),("EDIT",edits[j])):
            assert all(list(map(len,x))==list(map(len,y)) for x,y in zip(seq,original,strict=True))
            c=counts(seq,pages,stock,audit)
            if m=="PAGE":check_profile(c,a["moments"])
            else:
                check_edit(c,b)
                assert sha256(encode(seq)).hexdigest()==edit["generated_sha256"]["EDIT"][j]
            assert c["den"]==o["den"]
            draws[m].append(c["num"])
    assert len(draws["EDIT"])==len(draws["PAGE"])==19
    return dict(observed=o,draws=draws,forecast=forecast)


def assess(book,audit):
    groups=sorted(book)
    observed=np.stack([rates(book[g]["observed"]) for g in groups])
    dens=np.array([book[g]["observed"]["den"] for g in groups])
    # A group without adjacent-record opportunities gets the old descriptive zero.
    draw={}
    for m in ("PAGE","EDIT"):
        ns=np.array([book[g]["draws"][m] for g in groups])
        draw[m]=ns/np.maximum(1,dens[:,None,:])
    totals={};primary={}
    for flex in (False,True):
        tag="group" if flex else "common"
        cases={}
        def fit(label,keep,ip,ie):
            m=geometry(observed[keep,:5],draw["PAGE"][keep][:,ip,:5].mean(axis=1),
                       draw["EDIT"][keep][:,ie,:5].mean(axis=1),flex,audit)
            cases[label]=m
        allg=np.arange(len(groups));allc=np.arange(19)
        fit("full",allg,allc,allc)
        for ix,g in enumerate(groups):fit("omit_group/"+g,allg[allg!=ix],allc,allc)
        for j in allc:
            de=allc[allc!=j]
            fit("omit_page_draw/"+str(j),allg,de,allc)
            fit("omit_edit_draw/"+str(j),allg,allc,de)
        statuses={r["status"] for r in cases.values()}
        primary[tag]=statuses.pop() if len(statuses)==1 else "SENSITIVE"
        totals[tag]=cases
    fc={k:interval([book[g]["forecast"][k] for g in groups],2259111)
        for k in ("profile_minus_edit","mixture_minus_profile","mixture_minus_edit")}
    for x in fc.values():
        x["gain"]=x["min_delete"]>.02 and x["low"]>0
    return dict(groups=groups,geometry=totals,robust_status=primary,forecast=fc,
                means=dict(observed=observed.mean(axis=0).tolist(),**{m:a.mean(axis=(0,1)).tolist() for m,a in draw.items()}),
                zero_adjacent=[g for g,d in zip(groups,dens) if not d[4]])
