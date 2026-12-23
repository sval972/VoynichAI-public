"""Exact full-word identity affinity after equalizing four faces' shape opportunities."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from math import lcm
import numpy as np
from src.statistics import leaf_pairing as parent

MODES=("SHAPE_TOKEN","SHAPE_TYPE","ANY_TOKEN")


def counts(ledger,profile,leaves,v):
    result={(g,side):Counter() for g in leaves for side in ("r","v")}
    if v=="FG_FSG":
        rows=((r["group"],*r["key"],r) for r in ledger if r["disposition"]=="ACCEPT")
    else:
        rows=((r["group"],r["page"],r["locus"],r) for r in profile["views"][v]["frames"])
    for g,p,k,r in rows:
        if g not in leaves or p not in (g+"r",g+"v") or (p,k)==parent.MASKED:continue
        result[g,p[-1]].update(r["words"] if v=="FG_FSG" else r["text"].split(" "))
    for (g,s),book in result.items():
        assert set(book)==leaves[g][1+int(s=="v")]
    return result


def cells(book,mode):
    pool=defaultdict(Counter)
    for w,n in book.items():
        key=() if mode=="ANY_TOKEN" else (len(w),w[0],w[-1])
        pool[key][w]=1 if mode=="SHAPE_TYPE" else n
    return pool


def compare(faces,audit):
    weight=active=0
    same=cross=F()
    for key in set.intersection(*(set(p) for p in faces)):
        a,b,c,d=(p[key] for p in faces)
        n=tuple(x.total() for x in (a,b,c,d))
        q=min(n);weight+=q
        def hit(left,right,nleft,nright):
            return F(sum(v*right.get(w,0) for w,v in left.items()),nleft*nright)
        true=hit(a,c,n[0],n[2])+hit(b,d,n[1],n[3])
        wrong=hit(a,d,n[0],n[3])+hit(b,c,n[1],n[2])
        if audit:
            delta=F()
            possible=False
            for w in a.keys() | b.keys() | c.keys() | d.keys():
                x=F(a[w],n[0])-F(b[w],n[1])
                y=F(c[w],n[2])-F(d[w],n[3])
                delta+=x*y
                possible |= bool(x and y)
            assert delta==true-wrong
        else:
            possible=any((a[w]*n[1]!=b[w]*n[0]) and (c[w]*n[3]!=d[w]*n[2]) for w in a.keys()|b.keys()|c.keys()|d.keys())
        active+=q*int(possible)
        same+=q*true/2
        cross+=q*wrong/2
    return [str(same/weight) if weight else "0",str(cross/weight) if weight else "0",weight,active]


def stratum(names,books,mode,seed,audit,draws=1999):
    pools={(g,s):cells(books[g,s],mode) for g in names for s in ("r","v")}
    pairs=list(combinations(range(len(names)),2))
    grid={}
    rows=[]
    for i,j in pairs:
        for k,l in pairs:
            scores=compare([pools[names[i],"r"],pools[names[j],"r"],pools[names[k],"v"],pools[names[l],"v"]],audit)
            val=F(scores[0])-F(scores[1])
            grid[i,j,k,l]=val
            grid[i,j,l,k]=-val
            if (i,j)==(k,l):rows.append([names[i],names[j],*scores])
    denominator=lcm(*(v.denominator for v in grid.values()))
    ints={k:int(v*denominator) for k,v in grid.items()}
    rng=np.random.default_rng(int.from_bytes(sha256(seed.encode()).digest()[:8],"big"))
    null=[]
    for d in range(draws):
        perm=rng.permutation(len(names)).tolist()
        null.append(sum(ints[i,j,perm[i],perm[j]] for i,j in pairs))
    return dict(groups=names,pairs=rows,denominator=hex(denominator),draws=[hex(n) for n in null])


def assess(strata):
    rows=[r for s in strata for r in s["pairs"]]
    if not rows:return dict(status="INSUFFICIENT_SUPPORT")
    true=[F(r[2]) for r in rows];cross=[F(r[3]) for r in rows]
    delta=[a-b for a,b in zip(true,cross)]
    n=len(rows)
    groups=sorted({g for r in rows for g in r[:2]})
    observed=sum(delta)
    omissions=[]
    for g in groups:
        x=[d for r,d in zip(rows,delta) if g not in r[:2]]
        if x:omissions.append(sum(x)/len(x))
    span=[observed/n,*omissions]
    denom=lcm(*(int(s["denominator"],16) for s in strata))
    sim=[0]*len(strata[0]["draws"])
    for s in strata:
        factor=denom//int(s["denominator"],16)
        for i,val in enumerate(s["draws"]):
            sim[i]+=factor*int(val,16)
    assert (observed*denom).denominator==1
    p=(1+sum(v>=observed*denom for v in sim))/(1+len(sim))
    pminus=(1+sum(v<=observed*denom for v in sim))/(1+len(sim))
    active_pairs=sum(r[5]>0 for r in rows)
    active_strata=sum(any(r[5]>0 for r in s["pairs"]) for s in strata)
    supported=len(groups)>=8 and active_strata>=3 and active_pairs>=6 and sum(r[5] for r in rows)>=20
    if not supported:status="INSUFFICIENT_SUPPORT"
    elif min(span)>F(1,1000) and p<=.025:status="POSITIVE_IDENTITY_AFFINITY"
    elif max(span)<F(-1,1000) and pminus<=.025:status="REVERSED_IDENTITY_AFFINITY"
    else:status="AFFINITY_UNRESOLVED"
    return dict(status=status,pairs=n,groups=len(groups),strata=len(strata),active_pairs=active_pairs,
                active_strata=active_strata,opportunity_weight=sum(r[4] for r in rows),active_weight=sum(r[5] for r in rows),
                true_per_thousand=float(1000*sum(true)/n),crossed_per_thousand=float(1000*sum(cross)/n),
                delta_per_thousand=float(1000*observed/n),delta_range=[float(1000*min(span)),float(1000*max(span))],
                positive_tail=p,negative_tail=pminus,wins=sum(d>0 for d in delta),ties=sum(d==0 for d in delta),
                sum_exact=str(observed))
