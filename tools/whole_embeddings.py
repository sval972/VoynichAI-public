"""Small exact monotone correspondence. All indices one-based, None means unassigned."""
from itertools import combinations,product
from collections import Counter
from math import comb
from fractions import Fraction as F
import sys

def C(n,k):return comb(n,k) if 0<=k<=n else 0

def forced_count(n,m,fixed):
    """Extras only, split at forced matches."""
    x,y=0,0
    ans=1
    for i,j in sorted(fixed.items())+[(n+1,m+1)]:
        if i<=x or j<=y:return 0
        ans*=C(j-y-1,i-x-1)
        x,y=i,j
    return ans

def assignments(n,m,missing,anchors):
    if not 2<=n<=10 or not 2<=m<=12 or missing not in (0,1) or m<n-missing:raise ValueError
    # Enumerate removed rows and ordered injections of everything else.
    for skip in combinations(range(1,n+1),missing):
        for target in combinations(range(1,m+1),n-missing):
            t=iter(target)
            q=tuple(next(t) if j not in skip else None for j in range(1,n+1))
            if all(q[i-1]==v for i,v in anchors.items()):yield q

def joint(n,m,missing,i,j,anchors):
    if not 1<=i<j<=n or n>10 or m>12 or missing not in (0,1):raise ValueError
    out=Counter()
    for gone in (range(1,n+1) if missing else (0,)):
        if gone in anchors:continue
        for a,b in product(*([None] if x==gone else range(1,m+1) for x in (i,j))):
            forced={x:y for x,y in [(i,a),(j,b)] if y is not None}
            if any(x in anchors and anchors[x]!=y for x,y in forced.items()):continue
            adjusted={x-int(0<gone<x):v for x,v in (anchors|forced).items()}
            k=forced_count(n-missing,m,adjusted)
            if k:out[a,b]+=k
    return out

def interval(n,values,i,j,lost=0,anchored=True):
    m=len(values)
    fk={1:1,n:m} if anchored else {}
    links=joint(n,m,lost,i,j,fk)
    assert links
    loose=list(product({x for x,y in links},{y for x,y in links}))
    def points(t):
        a,b=t
        if a is None or b is None:return None
        return int(values[a-1]>=values[b-1])+int(values[a-1]>values[b-1])
    def bounds(seq):
        y=[points(t) for t in seq]
        return (0,1) if None in y else (min(y)/2,max(y)/2)
    present=[t for t in links if None not in t]
    return dict(assignments=sum(links.values()),missing=sum(v for t,v in links.items() if None in t),
                loose=bounds(loose),joint=bounds(links),assigned=bounds(present) if present else None)

def envelope(w,l,t,u):
    n=2*(w+l+t+u)
    return F(2*w+t,n),F(2*w+t+2*u,n)
def main():
    tests=0
    for n in range(2,8):
        for lost,k in [(0,0),(0,1),(0,2),(0,3),(1,0)]:
            m=n+k
            for fixed in ({},{1:1,n:m}):
                q=list(assignments(n,m,lost,fixed))
                assert len(q)==(C(n-len(fixed),lost)*C(m-len(fixed),n-lost-len(fixed)))
                if not lost:
                    for i in range(1,n+1):
                        assert {v[i-1] for v in q}==({fixed[i]} if i in fixed else set(range(i,i+k+1)))
                for i,j in combinations(range(1,n+1),2):
                    assert Counter((v[i-1],v[j-1]) for v in q)==joint(n,m,lost,i,j,fixed)
                    tests+=1
    assert sum(joint(4,6,0,2,4,{}).values())==15
    assert joint(4,6,0,2,4,{})[3,4]==0 and joint(5,7,0,2,4,{})[3,6]==4
    # Reversal of value order preserves feasible indices.
    v=[0,8,3,5,2,2,0]
    a=interval(5,v,2,4)
    b=interval(5,[9-t for t in v],2,4)
    assert a['joint']==(1,1) and b['joint']==(0,0) and a['loose']==b['loose']==(0,1)
    c=interval(5,[0,6,6,6,0],2,4,1)
    assert c['assigned']==(.5,.5) and c['missing']==6 and c['joint']==(0,1)
    assert interval(5,[0,7,5,3,0],2,4,1)['assigned']==(1,1)
    assert envelope(9,4,3,4)==(F(21,40),F(29,40))
    assert envelope(9,4,3,5)[0]==F(1,2) and envelope(9,4,3,6)[0]<F(1,2)
    try:list(assignments(11,12,0,{}))
    except ValueError:pass
    else:raise AssertionError
    print('PASS',tests,'joint count tables',a,b,c,envelope(9,4,3,4))
if __name__=='__main__':
    assert __debug__
    main()
