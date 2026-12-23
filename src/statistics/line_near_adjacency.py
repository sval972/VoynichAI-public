"""Exact near-adjacency expectation within fixed line word inventories."""

from collections import defaultdict
from fractions import Fraction
from itertools import product

from src.statistics.edit_seed_components import adjacent


def edit_one(a,b,audit=False):
    if not audit:
        return a!=b and adjacent(a,b)
    if abs(len(a)-len(b))>1 or a==b:
        return False
    costs = list(range(len(b)+1))
    for i,x in enumerate(a,1):
        row = [i]
        for j,y in enumerate(b,1):
            row.append(min(row[-1]+1,costs[j]+1,costs[j-1]+(x!=y)))
        costs = row
    return costs[-1]==1


def slot_blocks(words,units):
    blocks = defaultdict(list)
    keys = []
    for i,(w,u) in enumerate(zip(words,units,strict=True)):
        if i in (0,len(words)-1):
            key = ('FIXED',i)
        else:
            key = (len(w),len(u),w.startswith('q'),w.endswith('y'))
        keys.append(key)
        blocks[key].append(i)
    return [blocks[key] for key in keys]


def measure(words,units,audit=False):
    pools = slot_blocks(words,units)
    cache = {}

    def related(i,j):
        if audit:
            return edit_one(tuple(words[i]),tuple(words[j]),True) and edit_one(units[i],units[j],True)
        key = min(i,j),max(i,j)
        if key not in cache:
            cache[key] = edit_one(words[i],words[j]) and edit_one(units[i],units[j])
        return cache[key]

    observed,expected,movable = 0,Fraction(),0
    for i,(left,right) in enumerate(zip(pools,pools[1:])):
        observed += related(i,i+1)
        candidates = ((a,b) for a,b in product(left,right) if a!=b)
        if audit:
            valid = [related(a,b) for a,b in candidates]
            p = Fraction(sum(valid),len(valid))
        else:
            total = len(left)*len(right)-(len(left) if left==right else 0)
            p = Fraction(sum(related(a,b) for a,b in candidates),total)
        expected += p
        movable += 0<p<1
    return observed,expected,movable
