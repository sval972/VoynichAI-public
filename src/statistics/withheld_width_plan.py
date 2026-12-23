"""Complete literal forecasts from a common hidden piece-width prior."""

from collections import Counter, defaultdict
from math import fsum, log2

from src.statistics import matched_block_emission as emission


def width(row):
    return tuple(len(w) for _,w in row['pieces'])


def plan_counts(rows):
    counts = defaultdict(Counter)
    for r in rows:
        role = r['pieces'][0][0][0]
        counts[role,len(r['word'])][width(r)] += 1
    return counts


def plans(counts,role,length):
    values = counts.get((role,length),Counter()).copy()
    values[(1,)*length] += 8
    assert all(sum(w)==length and min(w)>0 for w in values)
    return values


def shapes(role,vector):
    return [(role,emission.block_role(i,len(vector)),n) for i,n in enumerate(vector)]


def logsum(logs,audit=False):
    largest = max(logs)
    if audit:
        # Sum the smallest positive weights first in the reference.
        total = sum(2.0**(x-largest) for x in sorted(logs))
    else:
        total = fsum(2.0**(x-largest) for x in logs)
    return largest+log2(total)


def decode(role,vector,name,cache,rng,audit):
    return ''.join(emission.draw(cache[shape],name,rng,audit) for shape in shapes(role,vector))
