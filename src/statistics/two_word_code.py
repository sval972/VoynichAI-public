"""Exact same-count ambiguity in a finite word inventory."""

from collections import defaultdict
from itertools import product


def residual_collisions(words,budget=lambda:None):
    prefixes = defaultdict(list)
    suffixes = defaultdict(list)
    for long in sorted(words):
        budget()
        for i in range(1,len(long)):
            left,right = long[:i],long[i:]
            if left in words:
                prefixes[right].append((left,long))
            if right in words:
                suffixes[left].append((long,right))
    result = set()
    for remainder in sorted(prefixes.keys() & suffixes.keys()):
        budget()
        for (a,c),(b,d) in product(prefixes[remainder],suffixes[remainder]):
            assert len(a)<len(c) and a+b==c+d
            result.add((a,b,c,d))
    return result


def direct_collisions(words,budget=lambda:None):
    result = set()
    ordered = sorted(words)
    maximum = max(map(len,ordered),default=0)
    for a in ordered:
        budget()
        for b in ordered:
            text = a+b
            for j in range(len(a)+1,min(maximum,len(text)-1)+1):
                c,d = text[:j],text[j:]
                if c in words and d in words:
                    result.add((a,b,c,d))
    return result


def same_grouped(collision,view):
    a,b,c,d = collision
    return len(view[a])!=len(view[c]) and view[a]+view[b]==view[c]+view[d]
