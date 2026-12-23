"""Exact allocations of a fixed leading mark across lines in one form cell."""

from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from math import comb,log2


def agreements(n,k):
    assert 0<=k<=n
    return comb(k,2)+comb(n-k,2)


def terms(n,odds,tilt):
    for k in range(n+1):
        e = agreements(n,k)
        yield k,e,comb(n,k)*odds**k*tilt**e


def partition(sizes,odds,marked,tilt,audit=False):
    """Exact normalization and agreeing-pair moment for one mark-count cell."""
    choices = [list(terms(n,w,tilt)) for n,w in zip(sizes,odds,strict=True)]
    if audit:
        @lru_cache(maxsize=None)
        def suffix(i,left):
            if i==len(choices):
                return F(left==0),F()
            total,moment = F(),F()
            for k,e,weight in choices[i]:
                if k>left:
                    break
                mass,old = suffix(i+1,left-k)
                total += weight*mass
                moment += weight*(old+e*mass)
            return total,moment
        return suffix(0,marked)
    states = {0:(F(1),F())}
    for cell in choices:
        next_states = defaultdict(lambda:(F(),F()))
        for used,(mass,old) in states.items():
            for k,e,weight in cell:
                if used+k>marked:
                    break
                total,moment = next_states[used+k]
                next_states[used+k] = total+weight*mass,moment+weight*(old+e*mass)
        states = next_states
    return states[marked]


def extremes(sizes,marked):
    states = {0:(0,0)}
    for n in sizes:
        next_states = {}
        for used,(low,high) in states.items():
            for k in range(min(n,marked-used)+1):
                e = agreements(n,k)
                a,b = next_states.get(used+k,(low+e,high+e))
                next_states[used+k] = min(a,low+e),max(b,high+e)
        states = next_states
    return states[marked]


def score(sizes,marked_by_line,odds,tilt,audit=False):
    marked = sum(marked_by_line)
    normalizer,moment = partition(sizes,odds,marked,tilt,audit)
    assert normalizer>0
    weight = F(1)
    observed = 0
    for n,k,w in zip(sizes,marked_by_line,odds,strict=True):
        e = agreements(n,k)
        observed += e
        weight *= comb(n,k)*w**k*tilt**e
    probability = weight/normalizer
    assert 0<probability<=1
    return dict(probability_exact=str(probability),expected_exact=str(moment/normalizer),
                observed=observed,log2_probability=log2(probability.numerator)-log2(probability.denominator))
