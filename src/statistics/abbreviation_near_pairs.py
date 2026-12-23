"""Exact one-edit categories for paired written and expanded historical forms."""

from collections import Counter
from itertools import combinations

from src.statistics.edit_seed_components import adjacent


def distance_class(a, b, audit=False):
    if a == b:
        return 0
    if not audit:
        return 1 if adjacent(a,b) else 2
    if len(a) == len(b):
        return 1 if sum(x!=y for x,y in zip(a,b,strict=True))==1 else 2
    short, long = (a,b) if len(a)<len(b) else (b,a)
    if len(long)-len(short)!=1:
        return 2
    return 1 if any(long[:i]+long[i+1:]==short for i in range(len(long))) else 2


def classify(written, expanded, audit=False):
    assert len(written)==len(expanded)
    changes = [f!=d for f,d in zip(written,expanded,strict=True)]
    pairs = ((i,j) for j in range(1,len(written)) for i in range(j)) if audit else combinations(range(len(written)),2)
    matrices = {'ADJACENT':Counter(),'SEPARATED':Counter()}
    for i,j in pairs:
        fac = distance_class(written[i],written[j],audit)
        dipl = distance_class(expanded[i],expanded[j],audit)
        changed = int(changes[i])+int(changes[j])
        assert changed or fac==dipl
        position = 'ADJACENT' if j==i+1 else 'SEPARATED'
        category = f'{fac}{dipl}' if 1 in (fac,dipl) else 'OTHER'
        matrices[position][f'{category}{changed}'] += 1
    return matrices


def introduced(matrix):
    same = sum(n for k,n in matrix.items() if k[:2]=='10')
    distinct = sum(n for k,n in matrix.items() if k[:2]=='12')
    return same,distinct
