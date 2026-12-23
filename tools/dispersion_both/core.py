"""Conditional group power only, without a realized group allocation."""
from fractions import Fraction as F
from math import gcd
import conditional_group_dispersion as single


def require(ok):
    if not ok:
        raise ValueError


def normalize(panels, total):
    # Each panel has a forced minimum and contiguous positive integer weights.
    result = []
    for offset,row in panels:
        require(type(offset) is int and offset>=0 and row and
                all(type(x) is int and x>0 for x in row))
        total -= offset
        if len(row)>1:
            scale = gcd(*row)
            result.append(tuple(x//scale for x in row))
    require(type(total) is int and 0<=total<=sum(len(r)-1 for r in result))
    # Delay large factors until total-degree pruning is strongest.
    return sorted(result,key=len),total


def regions(null,wide):
    require(null.keys()==wide.keys() and min(null.values())>0 and min(wide.values())>0)
    u = single.cutoff(null)[0]
    l = -single.cutoff({-x:n for x,n in wide.items()})[0]
    return u,l


def outcomes(weights,den,u,l):
    # Common rejected alone, wide rejected alone, both, neither.
    # Weights may omit s >= max(u,l+1), all of which reject common alone.
    idx = [0]*4
    for x,n in weights.items():
        upper,lower = x>=u,x<=l
        idx[2 if upper and lower else 0 if upper else 1 if lower else 3] += n
    require(sum(idx)<=den)
    idx[0] += den-sum(idx)
    return tuple(F(x,den) for x in idx)


def calculate(panels,total):
    book,K = normalize(panels,total)
    den,cells = single.margins(book,K)
    null = single.joint(book,cells,K)
    require(sum(null.values())==den)
    require(sum(t*x for t,x in null.items()) ==
            sum(sum(x*t for x,t in zip(c,s)) for c,s in cells))
    widebook = [single.mix(row,(1,16)) for row in book]
    wide = single.joint(widebook,cells,K)
    wide_total = single.polynomial(widebook)[K]
    require(sum(wide.values())==wide_total)
    u,l = regions(null,wide)
    modbook = [single.mix(row,(2,8)) for row in book]
    moderate = single.joint(modbook,cells,K,max(u,l+1,1))
    mod_total = single.polynomial(modbook)[K]
    require(moderate.keys()=={k for k in null if k<max(u,l+1,1)})
    a,b,c = (outcomes(row,n,u,l) for row,n in
             [(null,den),(wide,wide_total),(moderate,mod_total)])
    require(a[0]+a[2]<=F(1,20) and b[1]+b[2]<=F(1,20))
    return u,l,(a,b,c)


def six(tables):
    return tuple(p for x in tables for p in (x[0]+x[2],x[1]+x[2]))


def passed(tables):
    a,b,c = tables
    return min(a[1]+a[2],b[0]+b[2])>=F(4,5)
