"""Construct nonnegative charges on distinct (item, substring) incidences.
Numerical search has no evidentiary status. Check exact witness separately.
"""
from collections import defaultdict
from itertools import combinations
from math import gcd
import numpy as np

DEN = 10**9
CAPS = (None, .75, .5, 1/3, .25)
TEMPS = (.1, .02, .004, .0008, .00016, .000032, .0000064)


def paths(w):
    for n in range(min(3,len(w))):
        for cuts in combinations(range(1,len(w)),n):
            yield frozenset(w[a:b] for a,b in zip((0,)+cuts,cuts+(len(w),)))


def stats(prices, den, k):
    costs = sorted((min(sum(p[t] for t in path) for path in paths(w))
                    for w,p in prices.items()), reverse=True)
    total = rest = sum(costs)
    omit = 0
    for amount in costs:
        if rest <= k*den:
            break
        rest -= amount
        omit += 1
    return (total+den-1)//den, omit, total


def construct(items,steps=100):
    """Projected ascent on softened minima. Fixed starts and cap grid."""
    global_index = []
    terms = []
    rows = []
    groups = defaultdict(list)
    for row,w in enumerate(items):
        ids = {}
        for path in paths(w):
            indices = []
            for t in sorted(path):
                if t not in ids:
                    ids[t] = len(global_index)
                    global_index.append((w,t))
                    groups[t].append(ids[t])
                indices.append(ids[t])
            terms.append(indices+[-1]*(3-len(indices)))
            rows.append(row)
    n = len(global_index)
    lookup = np.array(terms,dtype=np.int64)
    start = np.flatnonzero(np.diff(np.array([-1]+rows)))
    rows = np.array(rows)
    by_size = defaultdict(list)
    for ids in groups.values():
        if len(ids)>1:
            by_size[(len(ids)-1).bit_length()].append(ids)
    chunks = []
    for power, lists in sorted(by_size.items()):
        width = 2**power
        ind = np.array([lst+[-1]*(width-len(lst)) for lst in lists])
        chunks.append((ind,ind>=0,np.arange(1,width+1,dtype=float)))
    def project(y):
        x = np.ones(n+1)
        x[-1] = 0
        for loc, ok, ranks in chunks:
            values = np.where(ok,y[loc],-1e6)
            dec = np.sort(values,axis=1)[:,::-1]
            offsets = ((np.cumsum(dec,axis=1)-1)/ranks).max(axis=1)
            x[loc[ok]] = np.maximum(0,values-offsets[:,None])[ok]
        return x

    def snap(x):
        assert np.isfinite(x).all() and min(x)>=0
        out = {w:{} for w in items}
        for ids in groups.values():
            # Floor and distribute residual exactly. Reject larger numerical drift.
            raw = [float(x[j])*DEN for j in ids]
            counts = [int(a) for a in raw]
            left = DEN-sum(counts)
            assert 0<=left<=len(ids)
            for i in sorted(range(len(ids)),key=lambda a:counts[a]-raw[a])[:left]:
                counts[i]+=1
            for pos,v in zip(ids,counts):
                w,t = global_index[pos]
                out[w][t] = v
        return out

    origin = project(np.zeros(n+1))
    yield snap(origin)
    flat = lookup.ravel()
    take = flat>=0
    dest = flat[take]
    for cap in CAPS:
        x = origin.copy()
        for temp in TEMPS:
            y = x.copy()
            for j in range(steps):
                values = y[lookup].sum(axis=1)
                base = np.minimum.reduceat(values,start)
                if cap is not None:
                    base = np.minimum(base,cap)
                z = np.exp((base[rows]-values)/temp)
                normal = np.add.reduceat(z,start)
                if cap is not None:
                    normal += np.exp((base-cap)/temp)
                shares = z/normal[rows]
                grad = np.bincount(dest,np.repeat(shares,3)[take],minlength=n+1)
                nxt = project(y + temp/3*grad)
                y = nxt + (j/(j+3))*(nxt-x)
                x = nxt
        yield snap(x)


def integer_rank(items):
    alphabet = sorted(set(''.join(items)))
    pivots = {}
    for w in items:
        row = [w.count(c) for c in alphabet]
        for i in range(len(alphabet)):
            if not row[i]:
                continue
            if i not in pivots:
                pivots[i] = row
                break
            basis = pivots[i]
            row = [a*basis[i]-row[i]*b for a,b in zip(row,basis)]
            div = gcd(*row) or 1
            row = [a//div for a in row]
    return len(pivots)


def summarize(items,k,checker,steps=100):
    assert __debug__ and len(set(items))==len(items) and all(type(w) is str and w for w in items)
    init,end = (len({w[j] for w in items}) for j in (0,-1))
    rank = integer_rank(items)
    assert (init,end,rank)==checker.basics(items)
    certs=[]
    for charges in construct(items,steps):
        certificate = stats(charges,DEN,k)
        assert checker.check(items,k,charges,DEN)==certificate
        certs.append(certificate)
    floor = max([init,end,rank]+[a for a,b,c in certs])
    exceptions = max([0,init-k,end-k,rank-k]+[b for a,b,c in certs])
    assert (exceptions>0)==(floor>k)
    return dict(count=len(items),initial=init,final=end,rank=rank,
                charge=max(row[0] for row in certs),charge_exceptions=max(row[1] for row in certs),
                verified=len(certs),lower=floor,exceptions=exceptions)
