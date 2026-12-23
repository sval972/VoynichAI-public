"""Measure the effect of reversible EVA grouping on position-recovery ceilings."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import accumulate
import numpy as np

from tools.E1182 import segment
from src.statistics.currier_position_information import games

VIEWS = ("ZL_EVA","IT_EVA")
MODES = ("LITERAL","GROUPED","ROTATED","LENGTH")
PANELS = ("ALL","MOVABLE")


@lru_cache(maxsize=None)
def recodings(word,audit):
    units = segment(word,audit)
    if not units or len(units)<2:
        return None
    widths = tuple(map(len,units))
    n = len(units)
    rotations = Counter()
    for r in range(n):
        sizes = widths[r:]+widths[:r]
        ends = tuple(accumulate(sizes))
        pieces = tuple(word[a:b] for a,b in zip((0,*ends[:-1]),ends))
        assert "".join(pieces)==word and tuple(map(len,pieces))==sizes
        rotations[pieces]+=1
    return (len(word),n),len(set(widths))>1,(
        {tuple(word):1},{tuple(units):1},dict(rotations),{tuple(map(str,widths)):1})


def project(profile,roster,audit):
    assert profile["source_role"]=="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE" and not profile["protected_access"]
    members = {(g,p,k):s for g,p,k,s in roster["common_group_page_locus_style"]}
    assert len(members)==len(roster["common_group_page_locus_style"])
    assert all(s in "AB" and (p,k)!=("f111r","f111r.14") for (g,p,k),s in members.items())
    result,logs = {},{}
    for view in VIEWS:
        panels = {m:defaultdict(Counter) for m in PANELS}
        seen=set()
        counts=Counter()
        exclusions=[]
        for r in profile["views"][view]["frames"]:
            key = r["group"],r["page"],r["locus"]
            if key not in members:
                continue
            assert key not in seen
            seen.add(key)
            text = r["text"].split(" ")
            assert all(w.isascii() and w.islower() and w.isalpha() for w in text)
            for i,w in enumerate(text):
                encoded = recodings(w,audit)
                counts["input"]+=1
                if encoded is None:
                    exclusions.append([*key,i,"unsupported" if segment(w,audit) is None else "short"])
                    continue
                cell,movable,_ = encoded
                item=(key[0],members[key],(*cell,i==len(text)-1))
                panels["ALL"][item][w]+=1
                if movable:
                    panels["MOVABLE"][item][w]+=1
                counts["movable" if movable else "fixed"]+=1
        assert seen==set(members)
        result[view]=panels
        logs[view]=dict(lines=len(seen),words=dict(counts),exclusions=exclusions)
    return result,logs


def vectors(stock,audit):
    vocab=[set() for _ in MODES]
    for words in stock.values():
        for w in words:
            for alphabet,options in zip(vocab,recodings(w,audit)[2]):
                for u in options:
                    alphabet.update(u)
    indices=[{c:i for i,c in enumerate(sorted(a))} for a in vocab]
    def make(cell):
        length,n,_=cell
        return [np.zeros((length if i==0 else n,len(a)),dtype=np.int64) for i,a in enumerate(indices)]
    counts = {}
    totals = {}
    groups = Counter()
    for (g,s,cell),words in stock.items():
        arrays=make(cell)
        for word,freq in words.items():
            for target,idx,options in zip(arrays,indices,recodings(word,audit)[2]):
                for units,mult in options.items():
                    target[np.arange(len(units)),[idx[u] for u in units]]+=freq*mult
        assert all(np.all(arr.sum(axis=1)==words.total()*(cell[1] if i==2 else 1)) for i,arr in enumerate(arrays))
        counts[g,s,cell]=arrays
        if (s,cell) not in totals:
            totals[s,cell]=make(cell)
        for t,x in zip(totals[s,cell],arrays):
            t+=x
        groups[s,cell]+=1
    return counts,totals,groups


def solve(stock,audit,checkpoint):
    counts,totals,docs=vectors(stock,audit)
    outcomes={s:{} for s in "AB"}
    by_group=defaultdict(list)
    for g,s,cell in counts:
        by_group[g].append((s,cell))
    for g,queries in sorted(by_group.items()):
        local={}
        for style,other in (("A","B"),("B","A")):
            rows=[]
            for s,cell in sorted(queries):
                if s!=style:
                    continue
                trains=[]
                for label in (style,other):
                    own=counts.get((g,label,cell))
                    if docs[label,cell]-int(own is not None)<2:
                        break
                    mats=totals[label,cell]
                    mats=mats if own is None else [t-u for t,u in zip(mats,own)]
                    if mats[0][0].sum()<20:
                        break
                    trains.append(mats)
                if len(trains)!=2:
                    continue
                query=counts[g,s,cell]
                scores=[games(a,b,q,audit).tolist() for a,b,q in zip(*trains,query)]
                rows.append(dict(cell=cell,words=int(query[0][0].sum()),scores=scores))
            if rows:
                weights=[r["words"] for r in rows]
                local[style]=dict(words=sum(weights),scores=np.average([r["scores"] for r in rows],weights=weights,axis=0).tolist(),strata=rows)
                outcomes[style][g]=local[style]
        checkpoint(g,local)
    return outcomes


def evaluate(rows,seed):
    n=len(rows)
    if n<2:
        return dict(status="INSUFFICIENT_SUPPORT",groups=n)
    scores=np.asarray([r["scores"] for r in rows.values()])
    gains=scores[:,:,[0,2]]-scores[:,:,[1,3]]
    extra=gains[:,1:2,:]-gains[:,[0,2,3],:]
    vals=np.concatenate((gains,extra),axis=1)
    omit=np.concatenate((vals.mean(axis=0)[None,:,:],(vals.sum(axis=0)-vals)/(n-1)))
    low,high=omit.min(axis=0),omit.max(axis=0)
    boot=np.random.default_rng(seed).integers(n,size=(2000,n))
    ci=np.quantile(vals[boot].mean(axis=1),[.025,.975],axis=0)
    main=(low[1]>.015)&(ci[0,1]>.005)
    specific=(low[4:]>.01)&(ci[0,4:]>0)
    words=sum(r["words"] for r in rows.values())
    if n<8 or words<300:
        status="INSUFFICIENT_SUPPORT"
    elif main.all() and specific.all():
        status="GROUPING_SPECIFIC_BOTH_GAMES"
    elif main.all():
        status="GROUPED_BOTH_CEILINGS_ONLY"
    elif main.any():
        status="GROUPED_ONE_CEILING"
    elif ((high[1]<.005)&(ci[1,1]<.015)).all():
        status="NO_MATERIAL_GROUPED_EXCESS"
    else:
        status="UNRESOLVED"
    return dict(status=status,groups=n,words=words,scores=scores.mean(axis=0).tolist(),effects=vals.mean(axis=0).tolist(),
                omission_low=low.tolist(),omission_high=high.tolist(),interval=ci.tolist())
