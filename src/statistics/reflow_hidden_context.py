"""Paired hidden names on identical passages before and after changing line breaks."""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import combinations,groupby
import numpy as np
from src.statistics import hidden_word_context as hidden
from src.statistics.lemma_control import sentences,eligible
from src.statistics import leaf_pairing
from src.statistics.leaf_return_process import ordered_rows
from src.statistics.readable_hidden_context import COUNTS


def geometry(ledger,profile,split,meta,owned):
    # Replace spellings by placeholders before calling eligibility and ordering routines.
    fg=[]
    for r in ledger:
        row={k:r[k] for k in ("group","key","disposition")}
        if row["disposition"]=="ACCEPT":
            row["words"]=["x"]*(1 if tuple(row["key"])==leaf_pairing.MASKED else len(r["words"]))
        fg.append(row)
    eva={k:profile[k] for k in ("source_role","protected_access")}
    eva["views"]={}
    for v in leaf_pairing.VIEWS[:2]:
        frames=[]
        for r in profile["views"][v]["frames"]:
            row={k:r[k] for k in ("group","page","locus")}
            n=1 if (r["page"],r["locus"])==leaf_pairing.MASKED else 1+r["text"].count(" ")
            row["text"]=" ".join(["x"]*n)
            frames.append(row)
        eva["views"][v]={"frames":frames}
    leaves,log=leaf_pairing.select(fg,eva,split,meta,owned=owned)
    layout={}
    for v in leaf_pairing.VIEWS:
        rows,gaps=ordered_rows(fg,eva,leaves[v],v)
        layout[v]={g:{s:[len(r) for r in rows[g,s]] for s in "rv"} for g in leaves[v]}
    return layout,log


def source(raw,name):
    tokens=[]
    dispositions=Counter()
    seen=set()
    for i,(comments,rs) in enumerate(sentences(raw)):
        ids=[x[12:] for x in comments if x.startswith("# sent_id = ")]
        assert len(ids)==1 and ids[0] not in seen
        seen.add(ids[0])
        words,ds=eligible(rs)
        dispositions.update(d[2] for d in ds)
        tokens.extend((i,t[0],t[1]) for t in words)
    if name in COUNTS:assert (len(seen),len(tokens))==COUNTS[name]
    return tokens,dict(sentences=len(seen),eligible=len(tokens),dispositions=dict(dispositions))


def segmentation(tokens,sizes):
    assert sum(sizes)==len(tokens) and min(sizes)>=1
    natural=[[i for i,t in entries][1:] for _,entries in groupby(enumerate(tokens),lambda pair:pair[1][0])]
    written=[]
    i=0
    for n in sizes:
        written.append(list(range(i+1,i+n)))
        i+=n
    return natural,written


def pages(tokens,layout):
    leaves=sorted(layout,key=lambda g:int(g[1:]))
    required=sum(1+n for g in leaves for s in "rv" for n in layout[g][s])
    if required>len(tokens):raise ValueError("historical supply below geometry")
    spare=len(tokens)-required
    books=[{},{}]
    details={}
    offsets={}
    used=0
    for index,g in enumerate(leaves):
        start=used+(2*index+1)*spare//(2*len(leaves))
        for side in "rv":
            sizes=[1+n for n in layout[g][side]]
            end=start+sum(sizes)
            part=tokens[start:end]
            partitions=segmentation(part,sizes)
            details[g,side]=(part,*partitions)
            for model,rows in enumerate(partitions):
                books[model][g,side]=[[part[i][2] for i in row] for row in rows if row]
            ids=" ".join(str(s)+"."+str(i) for s,i,w in part)
            offsets[g+side]=[start,end,sha256(ids.encode()).hexdigest()]
            used+=sum(sizes)
            start=end
    assert used==required
    return books,details,offsets


def positions(part,rows):
    refs={}
    for row in rows:
        for i,k in enumerate(row):
            cues=[]
            if i:cues.append((0,part[row[i-1]][2]))
            if i+1<len(row):cues.append((1,part[row[i+1]][2]))
            role=0 if len(row)==1 else 1 if i==0 else 3 if i==len(row)-1 else 2
            assert k not in refs
            refs[k]=(role,cues)
    return refs


def face(part,natural,wrapped,fits,audit):
    places=[positions(part,r) for r in (natural,wrapped)]
    tracks=defaultdict(list)
    for pos in places[0]:tracks[part[pos][2]].append(pos)
    cells=defaultdict(list)
    for w,indices in tracks.items():
        if fits[0].leaves[w]<2:continue
        roles=Counter(places[0][i][0] for i in indices)
        cells[len(w),w[0],w[-1],*(roles[i] for i in range(4))].append(w)
    by_den=defaultdict(lambda:np.zeros(12))
    cache=[{},{}]
    for ws in cells.values():
        den=len(ws)-1 if len(ws)%2==0 else len(ws)
        for a,b in combinations(sorted(ws),2):
            rec=[]
            actual=[]
            for model,layout in ((0,0),(0,1),(1,1)):
                fit=fits[model]
                row=None
                cues=[[],[]]
                if min(fit.leaves[a],fit.leaves[b])>=2:
                    for w in (a,b):
                        if w not in cache[model]:cache[model][w]=fit.excluded(w)
                    blocked=cache[model][a]|cache[model][b]
                    cues=[[(s,z) for i in tracks[w] if i in places[layout]
                           for s,z in places[layout][i][1] if z not in blocked and z in fit.words] for w in (a,b)]
                    if all(cues):row=hidden.question(fit,a,b,cues,blocked,audit)
                if not rec and row is None:break
                actual.append([sorted(z for s,z in c) for c in cues])
                rec.append(row)
            if len(rec)!=3:continue
            credits=[r["credit"][0] if r else .5 for r in rec]
            bits=[r["bits"][0] if r else 0. for r in rec]
            directed=[r["credit"][1] if r else .5 for r in rec]
            changed=actual[0]!=actual[1]
            if not changed:assert credits[0]==credits[1] and abs(bits[0]-bits[1])<1e-8
            by_den[den]+=np.array([1,*credits,*bits,*directed,int(changed),int(rec[2] is None)])
    return [[d,np.round(vals,8).tolist()] for d,vals in sorted(by_den.items())]


def evaluate(groups,seed):
    totals=[]
    n_pairs=0
    for g,pages_ in sorted(groups.items()):
        total=sum((np.array(vals)/den for p in pages_ for den,vals in p),np.zeros(12))
        if total[0]:
            n_pairs+=total[0]
            totals.append(total[1:]/total[0])
    n=len(totals)
    if n<2:return dict(status="INSUFFICIENT_SUPPORT",groups=n,expected_pairs=n_pairs)
    arr=np.array(totals)
    means=arr.mean(axis=0)
    losses=arr[:,0]-arr[:,2]
    full=losses.mean()
    om=(losses.sum()-losses)/(n-1)
    draws=arr[np.random.default_rng(seed).integers(n,size=(2000,n))].mean(axis=1)
    ci=np.quantile(draws[:,0]-draws[:,2],[.025,.975])
    base_low=float(np.quantile(draws[:,0],.025))
    if n<12 or n_pairs<100:status="INSUFFICIENT_SUPPORT"
    elif means[0]<=.55 or base_low<=.5:status="BASELINE_UNESTABLISHED"
    elif full>.10 and min(om)>.05 and ci[0]>.05:status="SUBSTANTIAL_LAYOUT_LOSS"
    elif full<-.10 and max(om)<-.05 and ci[1]<-.05:status="SUBSTANTIAL_LAYOUT_GAIN"
    elif max(abs(x) for x in [full,*om,*ci])<.05:status="WITHIN_FIVE_POINTS"
    else:status="UNRESOLVED_LAYOUT_EFFECT"
    return dict(status=status,groups=n,expected_pairs=n_pairs,credit=means[:3].tolist(),bits=means[3:6].tolist(),
                directed_credit=means[6:9].tolist(),query_changed=means[9],fully_blind_after_wrap=means[10],
                baseline_lower=base_low,loss=full,omissions=[min(om),max(om)],fixed_score_interval=ci.tolist())
