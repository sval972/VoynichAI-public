"""Exact E1847 mean constraints and tiny exchange-law checks. No data files."""
from fractions import Fraction as Q
from itertools import product,combinations
from math import inf,prod


def ratios(x,y):
    if x==y:
        return Q(1),Q(1)
    hi,lo=max(x,y),min(x,y)
    if not lo or hi==1:
        return inf,inf if hi-lo==1 else (1+hi-lo)/(1-hi+lo)
    return max(hi/lo,(1-lo)/(1-hi)),(1+hi-lo)/(1-hi+lo)


def polygon(x,y,d):
    h=Q(1,20000)
    # Closed limits of displayed rounding bands. Include x+y=1 kink.
    lines=[(a,b,c+q*h) for a,b,c in [(1,0,x),(0,1,y),(1,-1,d)] for q in [-1,1]]+[(1,1,Q(1))]
    vertices=set()
    for (a,b,u),(s,t,v) in combinations(lines,2):
        den=a*t-b*s
        if den:
            X,Y=(u*t-b*v)/den,(a*v-s*u)/den
            if max(abs(X-x),abs(Y-y),abs(X-Y-d))<=h:
                vertices.add((X,Y))
    assert vertices
    return vertices


def limits():
    for label,f,b,g in [('ZL',4723,1991,2732),('IT',4173,2526,1647),
                         ('abbr',4823,4646,176),('expanded',4136,4536,-400)]:
        x,y,d=(Q(z,10000) for z in (f,b,g))
        v=polygon(x,y,d)
        a,c=zip(*(ratios(i,j) for i,j in v))
        print(label,'plug rates',float(ratios(x,y)[0]),'plug gap',float((1+abs(d))/(1-abs(d))),
              'ranges',*[float(k) for k in (min(a),max(a),min(c),max(c))],
              'lower exact',min(a))


def law_check():
    for i,j in product(range(21),repeat=2):
        x,y=Q(i,20),Q(j,20)
        r,weak=ratios(x,y)
        q=max(0,x+y-1)
        p={(1,1):q,(1,0):x-q,(0,1):y-q,(0,0):1-x-y+q}
        assert min(p.values())>=0 and sum(p.values())==1
        assert sum(k[0]*v for k,v in p.items())==x and sum(k[1]*v for k,v in p.items())==y
        if r!=inf:
            assert all(p[a,b]<=r*p[b,a] for a,b in p)
            assert r==max(v/p[b,a] for (a,b),v in p.items() if v)
        else:
            assert any(v and not p[b,a] for (a,b),v in p.items())
        assert r>=weak
    # Fractional words, arbitrary masses on both orientations, including mass on ties.
    for a,b in product([Q(0),Q(1,3),Q(3,4),Q(1)],repeat=2):
        for u,v in product(range(1,6),repeat=2):
            x,y=((u*A+v*B+Q(1,2))/(u+v+1) for A,B in [(a,b),(b,a)])
            assert ratios(x,y)[0]<=max(Q(u,v),Q(v,u))
    print('sharp constructions, endpoints and fractional scores passed')


def chain():
    initial=[Q(2,3),Q(1,3)]
    t=[[Q(3,4),Q(1,4)],[Q(2,5),Q(3,5)]]
    def factors(line):
        return [initial[line[0]]]+[t[a][b] for a,b in zip(line,line[1:])]
    for line in product(range(2),repeat=6):
        x=factors(line)
        for i,j in combinations(range(6),2):
            changed=list(line)
            changed[i],changed[j]=line[j],line[i]
            y=factors(changed)
            idx={k for k in (i,j,i+1,j+1) if k<len(line)}
            assert prod(x)/prod(y)==prod(x[k]/y[k] for k in idx)
            assert prod(x)/prod(y)<=3**len(idx)
    print('adjacent, separated and end swaps passed')


if __name__=='__main__':
    assert __debug__
    law_check()
    chain()
    limits()
