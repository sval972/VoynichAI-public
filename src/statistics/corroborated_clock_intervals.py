"""Test rotation on uninterrupted spans of exactly matching, uniquely located internal words."""
from collections import Counter,defaultdict
from itertools import accumulate,groupby,pairwise
from src.statistics import unanchored_reading_code as reading, native_phase_cycles as cycles
from src.statistics.transcription_cut_alignment import possible


def word_positions(words,target,code,audit):
    if min(len(words),len(target))<3 or any(c not in code for w in words for c in w):
        return {}
    source=["".join(code[c] for c in w) for w in words]
    if not all(source):return {}
    _,options=possible("".join(source),"".join(target),audit)
    x=[0,*accumulate(map(len,source))]
    y=[0,*accumulate(map(len,target))]
    target_span={(y[i],y[i+1]):i for i in range(1,len(target)-1)}
    joined={}
    for i in range(1,len(source)-1):
        a,b=options[x[i]],options[x[i+1]]
        if len(a)!=1 or len(b)!=1:continue
        j=target_span.get((next(iter(a)),next(iter(b))))
        if j is not None and source[i]==target[j]:
            joined[i]=j
    return joined


def maps(books,folds,audit):
    fg=books["FG_FSG"]
    projections={}
    for view in ("ZL_EVA","IT_EVA"):
        other=books[view]
        keys=sorted(fg.keys() & other.keys())
        mapped={}
        for fold in range(5):
            fit=defaultdict(Counter)
            for k in keys:
                if folds[k[0]]!=fold and len(fg[k])==len(other[k]):
                    for a,b in zip(fg[k],other[k]):fit[a][b]+=1
            mono,_=reading.candidates(fit,audit)
            code={s:reading.best(table) for s,table in mono.items()}
            for k in keys:
                if folds[k[0]]==fold:mapped[k]=word_positions(fg[k],other[k],code,audit)
        projections[view]=mapped
    return projections


def group(keys,books,projections,views,audit):
    words={}
    edges=[]
    intervals=[]
    islands=[]
    total=covered=retained=0
    for key in keys:
        fg=books["FG_FSG"][key]
        total+=len(fg)-1
        cs=[Counter(books[v][key]) for v in ("FG_FSG",*views)]
        positions=sorted(set.intersection(*(set(projections[v][key]) for v in views)))
        for _,grouped in groupby(enumerate(positions),key=lambda row:row[1]-row[0]):
            ranks=[i for _,i in grouped]
            if len(ranks)<2:continue
            target_ranks=[[projections[v][key][i] for i in ranks] for v in views]
            assert all(all(b==a+1 for a,b in pairwise(ids)) for ids in target_ranks)
            covered+=len(ranks)-1
            unique=[]
            for n,i in enumerate(ranks):
                forms=(fg[i],*(books[v][key][target_ranks[j][n]] for j,v in enumerate(views)))
                if all(c[w]==1 for c,w in zip(cs,forms)):
                    unique.append((i,words.setdefault(forms,len(words))))
            retained+=len(unique)
            for (p,u),(q,v) in pairwise(unique):
                assert u!=v
                edges.append((u,v,q-p))
                intervals.append([key,p,q])
            islands.append([key,ranks[0],ranks[-1],[(ids[0],ids[-1]) for ids in target_ranks]])
    candidates=[cycles.pack(edges,s) for s in (0,23001,23002)]
    certs,div=max(candidates,key=lambda x:len(x[0]))
    if audit:
        assert cycles.independent_gcd(list(reversed(edges)))==div
        slots=set()
        for cert in certs:
            assert cycles.independent_gcd([edges[i] for i in reversed(cert)])==1
            for i in cert:
                k,p,q=intervals[i]
                claimed={(k,j) for j in range(p,q)}
                assert not slots & claimed
                slots.update(claimed)
    return dict(lines=len(keys),total=total,covered=covered,retained=retained,n_intervals=len(edges),lower=len(certs),
                divisor=div,certs=certs,edges=edges,intervals=intervals,islands=islands,
                vocabulary=sorted(words,key=words.get))


def decision(rows):
    out={k:sum(s[k] for s in rows.values()) for k in ('lines','total','covered','retained','n_intervals','lower')}
    positive=sum(s['lower']>0 for s in rows.values())
    n,low=out['covered'],out['lower']
    ratios=[(low-s['lower'])/(n-s['covered']) for s in rows.values() if s['covered']<n]
    minimum=min([low/n,*ratios]) if n else 0
    return dict(**out,affected=positive,least_omission=minimum,
                distributed=positive>=8 and n>=1000 and minimum>.01,group_data=rows)
