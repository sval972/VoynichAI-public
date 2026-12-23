"""Fitting-only E2359 contest. Words and donor labels leave custody only for safe fit groups."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from math import inf, log
from pathlib import Path
from statistics import mean
import gzip
import json

from src.statistics.campaign_books import observation, ordered_pages
from tools.phase1_donor_line_capacity import BASE, REFERENCE, BOOK, TRACE, checked


def key(*xs):
    return sha256(json.dumps(xs,separators=(",",":")).encode()).hexdigest()


def fitting_inputs():
    pages = ordered_pages()
    coords = [(p["page"],i) for p in pages for i in range(1,p["maximum"]+1)]
    dummy = {loc:(b"xx",)*4 for loc in coords}
    masks = {w:{(r["page"],r["ordinal"]):(r["group"],r["fold"]) for r in observation(dummy,w)[0]}
             for w in ("IT","ZL")}
    held = {g for mapping in masks.values() for g,fold in mapping.values() if fold==1}
    safe_pages = {p for mapping in masks.values() for (p,_),(g,_) in mapping.items() if g not in held}
    assert all(p not in safe_pages for mapping in masks.values() for (p,_),(g,_) in mapping.items() if g in held)
    def project(path, pin):
        return {(p,i):v for p,i,v in json.loads(gzip.decompress(checked(path,pin))) if p in safe_pages}
    words = project(REFERENCE/"known_book.json.gz",BOOK)
    trace = project(BASE/"timm_donor_trace.json.gz",TRACE)
    limits = {}
    n = 1
    for page in pages:
        for i in range(1,page["maximum"]+1):
            n = 0 if i==page["maximum"] else n+1
            limits[page["page"],i] = max(1,n-2)
    return masks,held,words,trace,coords,limits


def cohort(w, masks, held, words, trace, coords, limits):
    visible = {loc:g for loc,(g,f) in masks[w].items() if f==0 and g not in held and len(words[loc])>=3}
    queries = defaultdict(list)
    freq = defaultdict(Counter)
    for loc,g in visible.items():
        ws = words[loc]
        freq[g].update(ws)
        if loc[1]>=6 and len(ws)>=4:
            queries[loc[0],len(ws[2])].append(loc)
    cases = []
    for candidates in queries.values():
        if len(candidates)<2:
            continue
        for loc in candidates:
            p,i=loc
            mode,d,_=trace[loc][2]
            if mode!="LOCALY" or d<0 or coords[d][0]!=p:
                continue
            true=coords[d]
            options=[(p,j) for j in range(max(1,i-limits[loc]),i) if (p,j) in visible]
            if true not in options or len(options)<3:
                continue
            wrong=sorted((c for c in options if c!=true),key=lambda c:key("line",w,loc,c))
            truepair=[true,wrong[0]]
            falsepair=wrong[:2]
            alt=min((c for c in candidates if c!=loc),key=lambda c:key("word",w,loc,c))
            query=words[loc][2]
            off=sum(len(s)+1 for s in words[loc][:2])
            menus=[]
            for tag,pair in enumerate((truepair,falsepair)):
                order=sorted(pair,key=lambda c:key("menu",tag,w,loc,c))
                menus.append((tuple((i-c[1],tuple(words[c])) for c in order),
                              order.index(true) if true in order else None))
            cases.append((visible[loc],query,words[alt][2],off,menus))
    return cases,freq


@lru_cache(maxsize=65536)
def edit(a,b):
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        update=[i]
        for j,y in enumerate(b,1):
            update.append(min(update[-1]+1,row[j]+1,row[j-1]+(x!=y)))
        row=update
    return row[-1]/max(len(a),len(b))


def bins(candidate, width, x, freq):
    lag,ws=candidate
    starts=[0]
    for s in ws[:-1]:
        starts.append(starts[-1]+len(s)+1)
    values=(lag,len(ws),min(abs(t-x) for t in starts),sum(abs(len(s)-width)<=1 for s in ws),
            sum(freq[s] for s in ws)//len(ws))
    return tuple(min(31,(1+v).bit_length()-1) for v in values)


def fit(cases, freqs, train):
    freq=Counter()
    for g in train:
        freq.update(freqs[g])
    counts=[Counter(),Counter()]
    for g,q,_,x,menus in cases:
        if g in train:
            pair,truth=menus[0]
            for j,c in enumerate(pair):
                counts[int(j==truth)].update(enumerate(bins(c,len(q),x,freq)))
    assert counts[0].total()==counts[1].total()
    return freq, {(i,b):log((counts[1][i,b]+1)/(counts[0][i,b]+1)) for i in range(5) for b in range(32)}


def call(scores):
    a,b=scores
    return ((0 if a>b else 1),abs(a-b)) if a!=b else (None,0)


def predict(cases, valid, model):
    freq,odds=model
    out=[]
    for g,q,wrong,x,menus in cases:
        if g not in valid:
            continue
        calls={}
        for arm,word,(pair,truth) in zip(("genuine","absent","wrong_word"),(q,q,wrong),(menus[0],menus[1],menus[0])):
            spelling=call([-min(edit(word,s) for s in ws) for _,ws in pair])
            positional=call([sum(odds[k] for k in enumerate(bins(c,len(word),x,freq))) for c in pair])
            calls[arm]=dict(spelling=spelling,position=positional,truth=truth)
        out.append((g,calls,q==wrong))
    return out


def threshold(rows,method):
    margins={c[arm][method][1] for _,c,_ in rows for arm in ("genuine","absent") if c[arm][method][0] is not None}
    best=(0,inf)
    for t in margins:
        exact=false=0
        for _,c,_ in rows:
            is_true,margin=c["genuine"][method]
            exact+=int(margin>=t and is_true==c["genuine"]["truth"])
            choice,margin=c["absent"][method]
            false+=int(choice is not None and margin>=t)
        if 20*false<=len(rows):
            best=max(best,(exact,t))
    return best[1]


def run(w, cases, freqs):
    groups=sorted({r[0] for r in cases},key=lambda g:key("group",w,g))
    folds=[set(groups[k::3]) for k in range(3)]
    raw=defaultdict(Counter)
    totals=Counter()
    by_group=defaultdict(Counter)
    limits=[]
    for j,test in enumerate(folds):
        a,b=folds[(j+1)%3],folds[(j+2)%3]
        validation=predict(cases,a,fit(cases,freqs,b))+predict(cases,b,fit(cases,freqs,a))
        cutoffs={m:threshold(validation,m) for m in ("spelling","position")}
        limits.append({m:(None if t==inf else t) for m,t in cutoffs.items()})
        for g,c,_ in predict(cases,test,fit(cases,freqs,a|b)):
            totals[g]+=1
            for arm,part in c.items():
                for m,t in cutoffs.items():
                    ch,gap=part[m]
                    label="tie" if ch is None else "abstain" if gap<t else "correct" if ch==part["truth"] else "wrong"
                    raw[arm+"/"+m][label]+=1
                    if label=="correct":
                        by_group[g][arm+"/"+m]+=1
    gains={}
    for rival in ("genuine/position","wrong_word/spelling"):
        ds=[(by_group[g]["genuine/spelling"]-by_group[g][rival])/n for g,n in totals.items()]
        gains[rival]=dict(average=mean(ds),minimum_omit=min((sum(ds)-v)/(len(ds)-1) for v in ds))
    n=sum(totals.values())
    assert all(c.total()==n for c in raw.values()) and n==len(cases)
    passes=(len(groups)>=10 and 4*raw["genuine/spelling"]["correct"]>=n and
            20*raw["absent/spelling"]["wrong"]<=n and
            all(v["average"]>=.10 and v["minimum_omit"]>0 for v in gains.values()))
    return dict(slots=n,groups=len(groups),fold_group_counts=list(map(len,folds)),raw=raw,
                identical_wrong_spelling=sum(r[1]==r[2] for r in cases),gains=gains,
                thresholds=limits,passes=passes)


if __name__=="__main__":
    args=fitting_inputs()
    result={w:run(w,*cohort(w,*args)) for w in ("IT","ZL")}
    path=Path("results/preparation/phase1/selected_line_fit.json")
    with path.open("x",encoding="utf8") as out:
        json.dump(result,out,sort_keys=True,indent=2,allow_nan=False)
        out.write("\n")
    print(json.dumps(result,sort_keys=True))
