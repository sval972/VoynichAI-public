"""Exact matched-budget availability of two possibly overlapping contexts."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from math import comb


@lru_cache(maxsize=100_000)
def choose(n,k):
    return comb(n,k) if 0<=k<=n else 0


def fit(rows):
    shape = defaultdict(lambda:[Counter(),Counter(),Counter()])
    for row in rows:
        a,b = map(tuple,row['contexts'])
        left,right,both = shape[a[:2]]
        assert a[:2]==b[:2]
        left[a] += 1
        right[b] += 1
        both[a,b] += 1
    return dict(shape)


def inventory(contexts,fitted):
    a,b = map(tuple,contexts)
    left,right,both = fitted.get(a[:2],(Counter(),Counter(),Counter()))
    n = left.total()
    assert n==right.total()==both.total()
    return n,left[a],right[b],both[a,b]


def coverage(n,a,b,both,budget,threshold,audit=False):
    assert 0<=both<=min(a,b)<=max(a,b)<=n and a+b-both<=n and 0<=budget<=n
    if threshold==0:
        return Fraction(1)
    if min(a,b,budget)<threshold:
        return Fraction(0)
    if budget==n:
        return Fraction(1)
    total = choose(n,budget)
    a_low = sum(choose(a,i)*choose(n-a,budget-i) for i in range(threshold))
    b_low = sum(choose(b,j)*choose(n-b,budget-j) for j in range(threshold))
    x,y,z = a-both,b-both,n-a-b+both
    if audit:
        intersection = sum(choose(both,k)*choose(x,i-k)*choose(y,j-k)*choose(z,budget-i-j+k)
                           for i in range(threshold) for j in range(threshold) for k in range(min(i,j)+1))
    else:
        intersection = sum(choose(both,k)*choose(x,i)*choose(y,j)*choose(z,budget-k-i-j)
                           for k in range(threshold) for i in range(threshold-k) for j in range(threshold-k))
    result = Fraction(total-a_low-b_low+intersection,total)
    assert 0<=result<=1
    return result
