"""Per-view forecasts. No grade input and no delivery of individual lengths."""
import sys,json,math,random
from pathlib import Path
from collections import defaultdict,Counter
from functools import lru_cache
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sheet_pair_model import ABC
from inscribe_frame import fit,boost,choices
from math import log2,fsum,exp2

def normalize(v):
    m=max(v)
    z=log2(fsum(exp2(x-m) for x in v))
    p=[(x-m)-z for x in v]
    assert abs(fsum(map(exp2,p))-1)<1e-12
    return p
def law(C):
    n=sum(C.values());v=len(C)
    assert n>=v>0
    links=defaultdict(Counter)
    for word,t in C.items():
        assert word and set(word)<=set(ABC)
        for a,b in zip('^'+word,word+'$'):links[a][b]+=t
    @lru_cache(None)
    def logword(x):
        assert x and set(x)<=set(ABC)
        spell=fsum(log2((links[a][b]+1)/(sum(links[a].values())+len(ABC)+(a!='^')))
                    for a,b in zip('^'+x,x+'$'))
        t=spell+log2(v)
        if C[x]:
            y=log2(C[x])
            t=max(t,y)+log2(1+exp2(-abs(t-y)))
        return t-log2(n+v)
    return lambda opts:normalize([logword(a)+logword(b) for a,b in opts])
def reweight(p,b):
    if len(set(b))==1:return p
    return normalize([a+x for a,x in zip(p,b,strict=True)])
def compact(b):return ''.join(map(str,b))
def moved(b,c):return len({x-y for x,y in zip(b,c,strict=True)})>1
def shuffle(w,f,j,cells,listed):
    alt=set()
    for k,words in cells.items():
        flags=[x in listed for x in words]
        if any(flags) and not all(flags):
            tag=json.dumps(k,separators=(',',':'))
            random.Random(f'inscribe/20261221/{w}/{f}/{j}/'+tag).shuffle(flags)
        alt.update(x for x,b in zip(words,flags) if b)
    return alt
def table(w,bag,offers,labels,limit=99):
    import inscribe_independent as check
    sources=sorted({h for h,k,x,t in labels})
    exposure=Counter()
    for f in range(5):
        _,src,q,_=fit(bag,offers,labels,f)
        for i,h,e in q:exposure.update({x for pair in e for x in pair if x in src})
    top=sorted(exposure,key=lambda x:(-exposure[x],x))
    if len(top)>5:top=[x for x in top if exposure[x]>=exposure[top[4]]]
    result=[None]*len(offers)
    folds=[]
    for f in range(5):
        C,src,q,cells=fit(bag,offers,labels,f)
        baseline=law(C)
        direct=check.direct(C)
        offered=set().union(*cells.values())
        seen=offered.intersection(src)
        owners=defaultdict(set)
        for i,h,opts in q:
            for pair in opts:
                for x in pair:owners[x].add(h)
        free=set().union(*(set(a) for a in cells.values() if set(a)&seen and set(a)-seen))
        records=[]
        drop=[{x for x,v in src.items() if v-{s}} for s in sources]
        topminus=[set(src)-{x} for x in top]
        for i,h,opts in q:
            p=baseline(opts)
            b=boost(opts,src)
            z=reweight(p,b)
            assert result[i] is None
            r=dict(p=p,q=z,b=compact(b),novel=[int(C[x]==0)+int(C[y]==0) for x,y in opts],
                   drops=[compact(boost(opts,d)) for d in drop],
                   top=[compact(boost(opts,d)) for d in topminus],stress=[])
            check.verify_offer(r,direct,offers[i][2],C,labels,f,sources,top)
            result[i]=r
            records.append((r,opts,b))
        draws=[]
        for j in range(limit):
            alt=shuffle(w,f,j,cells,seen)
            check.verify_shuffle(w,f,j,cells,seen,alt)
            diff=seen^alt
            flips=changed=0
            for r,opts,b in records:
                y=boost(opts,alt)
                r['stress'].append(compact(y))
                flips+=moved(b,y)
                changed+=len(set(y))>1
            draws.append(dict(exchanged=len(diff),multi=sum(len(owners[x])>1 for x in diff),
                              compared=flips,vs_base=changed))
        folds.append(dict(fold=f,types=len(offered),movable=len(free),shared=sum(len(v)>1 for v in owners.values()),
                          movable_shared=sum(len(owners[x])>1 for x in free),listed=len(seen),
                          listed_shared=sum(len(owners[x])>1 for x in seen),draws=draws,N=sum(C.values()),V=len(C)))
    assert all(result)
    return dict(folds=folds,top_counts=[exposure[x] for x in top],sources=sources,questions=result)
def measures(p,z):
    g=[a-b for a,b in zip(z,p,strict=True)]
    def moments(logs):
        mu=fsum(exp2(l)*x for l,x in zip(logs,g))
        return mu,fsum(exp2(l)*(x-mu)**2 for l,x in zip(logs,g))
    return moments(p),moments(z)
def sensitivity(view,records,positions):
    by=Counter(x[3] for x in positions)
    weights=[1/(len(by)*by[x[3]]) for x in positions]
    assert abs(fsum(weights)-1)<1e-12
    out={}
    per=[measures(r['p'],r['q']) for r in records]
    for i,law in enumerate('pq'):
        mu=fsum(a*t[i][0] for a,t in zip(weights,per,strict=True))
        var=fsum(a*a*t[i][1] for a,t in zip(weights,per))
        assert (mu<=1e-12 if i==0 else mu>=-1e-12)
        sims=[]
        for j in range(100):
            rng=random.Random(f'inscribe/draw/{view}/{law}/{j}')
            v=[]
            for r,a in zip(records,weights):
                y=rng.random()
                for k,t in enumerate(r[law]):
                    y-=exp2(t)
                    if y<=0:break
                v.append(a*(r['q'][k]-r['p'][k]))
            sims.append(fsum(v))
        out[law]=dict(mean=mu,var=var,draws=sims,screen=sum(x>=.001 for x in sims))
    return dict(summary=out,moments=per)
