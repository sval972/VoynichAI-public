"""Cross-line equality under an exact page vocabulary and fixed slots."""

from collections import Counter
from fractions import Fraction


def overlap(left,right,audit=False):
    if audit:
        return sum(a==b for a in left for b in right)
    a,b = Counter(left),Counter(right)
    return sum(n*b[w] for w,n in a.items())


def probability(left,right,same,audit=False):
    if not same:
        return Fraction(sum(n*right[w] for w,n in left.items()),left.total()*right.total())
    assert left==right and left.total()>=2
    n = left.total()
    matches = sum(c*c for c in left.values())-n if audit else sum(c*(c-1) for c in left.values())
    return Fraction(matches,n*(n-1))
