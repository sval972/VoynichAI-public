"""Sharp unconstrained pair bounds, and tighter site-linked examples on inventions."""
from fractions import Fraction as F
from itertools import combinations,product
def interval(n,c,s,b):
    # total slots, called, measured credit sum, upper bound on bad calls
    assert 0<=s<=c<=n and n>0 and b>=0
    return F(max(0,s-b),n),F(min(n,s+b+n-c),n)

def checks():
    # Binary wins. Allow b flipped calls and every missing assignment.
    t=0
    for n in range(1,6):
        for obs in product((0,1,None),repeat=n):
            known=[v for v in obs if v!=None]
            for b in range(len(known)+1):
                w=[F(sum(v),n) for v in product(range(2),repeat=n)
                   if sum(j!=None and j!=k for j,k in zip(obs,v))<=b]
                assert interval(n,len(known),sum(known),b)==(min(w),max(w))
                t+=1
    # Two original sheets have 1 and 3 opportunities. The second includes two missing calls.
    x=[interval(1,1,1,0),interval(3,1,0,1)]
    mean=lambda v:sum(v)/len(v)
    possible=[mean((F(1),F(sum(v),3))) for v in product((0,1),repeat=3)]
    assert tuple(map(mean,zip(*x)))==(min(possible),max(possible))==(F(1,2),F(1))
    # One kept site is used in every pair. Move that one above all omissions.
    omitted=[1,2,3,4,5,6,7,8,9]
    assert sum(0>v for v in omitted)==0 and sum(10>v for v in omitted)==9
    # Refuse only pairs whose omitted member is high.
    assert sum(4.5>v for v in omitted if v<4.5)==4
    assert sum(4.5>v for v in omitted)==4
    # Exact affected weights for two connected sheets, then a budget over sites.
    edges=[('a','b',F(1,2)),('c','d',F(1,6)),('c','e',F(1,6)),('f','d',F(1,6))]
    people=set('abcdef')
    weight={p:sum(w for i,j,w in edges if p in (i,j)) for p in people}
    for b in range(7):
        affected=max(sum(w for i,j,w in edges if i in bad or j in bad) for bad in combinations(people,b))
        assert affected<=min(1,sum(sorted(weight.values(),reverse=True)[:b]))
    print(t,'binary cases plus sheet weights, overlap, one-sided mistakes and refusals')
if __name__=='__main__':
    assert __debug__
    checks()
