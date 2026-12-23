"""Independent exact checks, no array solver or shared path enumeration."""
from fractions import Fraction
from collections import Counter


def basics(items):
    # Fractional row reduction of transposed sign count matrix.
    counts = list(map(Counter, items))
    columns = [[Fraction(c[a]) for c in counts] for a in set().union(*counts)]
    r = 0
    for j in range(len(items)):
        p = next((i for i in range(r,len(columns)) if columns[i][j]), None)
        if p is None:
            continue
        columns[r], columns[p] = columns[p], columns[r]
        v = columns[r]
        for i in range(r+1,len(columns)):
            if columns[i][j]:
                q = columns[i][j]/v[j]
                columns[i] = [a-q*b for a,b in zip(columns[i],v)]
        r += 1
    return len(set(map(next,map(iter,items)))),len(set(map(next,map(reversed,items)))),r


def options(w):
    for i in range(1,len(w)+1):
        a = w[:i]
        if i==len(w):
            yield (a,)
        for j in range(i+1,len(w)+1):
            b = w[i:j]
            yield (a,b) if j==len(w) else (a,b,w[j:])


def check(items,k,charges,den):
    assert type(den) is int and den>0 and set(charges)==set(items) and len(items)==len(charges)
    spent = Counter()
    minima = []
    for w in items:
        costs = charges[w]
        assert all(type(x) is int and x>=0 for x in costs.values())
        spent.update(costs)
        price = den+1
        seen = set()
        for route in options(w):
            seen.update(route)
            total = sum(costs[t] for idx,t in enumerate(route) if t not in route[:idx])
            price = min(total,price)
        assert seen==set(costs)
        minima.append(price)
    assert all(c<=den for c in spent.values())
    need = sum(minima)
    keep = 0
    acc = 0
    for c in sorted(minima):
        if acc+c>k*den:
            break
        acc+=c
        keep+=1
    return -(-need//den),len(items)-keep,need


def verify_tiling(items,k,witness):
    assert len(items)==len(witness)
    pieces=set()
    for w,parts in zip(items,witness):
        assert 1<=len(parts)<=3 and all(parts) and ''.join(parts)==w
        pieces.update(parts)
    assert len(pieces)<=k
    return len(pieces)
