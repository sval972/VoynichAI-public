"""Aggregate information bounds. No assignments or samples are retained."""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import product
from math import comb
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import profile_pairs as pp

ZERO=(0,)*8


def add(a,b):
    return tuple(x+y for x,y in zip(a,b))


def local(labels,counts):
    answer=[]
    for index in (0,1,2,slice(None)):
        bins=Counter()
        for p,n in zip(labels,counts):
            bins[p[index]]+=n
        unlike=comb(sum(counts),2)-sum(comb(n,2) for n in bins.values())
        answer.extend((int(unlike>0),unlike))
    return tuple(answer)


def compositions(total,maxima):
    if len(maxima)==1:
        if 0<=total<=maxima[0]:
            yield (total,)
        return
    for first in range(max(0,total-sum(maxima[1:])),min(total,maxima[0])+1):
        for suffix in compositions(total-first,maxima[1:]):
            yield (first,)+suffix


def possibilities(labels,counts,capacities):
    # Only margin vectors, anonymous occupancy multiplicities and objective vectors.
    # No association between a category and an observed sheet is available here.
    if not labels or any(len(x)!=len(labels) or min(x)<0 for x in counts):
        raise ValueError('categories')
    if any(len(x)!=len(counts) or min(x)<0 for x in capacities):
        raise ValueError('dimensions')
    for j,row in enumerate(counts):
        if sum(row)!=sum(c[j]*n for c,n in capacities.items()):
            raise ValueError('inconsistent margins')
    slots=tuple(sorted(capacities.elements()))
    @lru_cache(None)
    def bounds(depth,left):
        if depth==len(slots):
            assert sum(map(sum,left))==0
            return {ZERO}
        result=set()
        for choice in product(*(compositions(n,row) for n,row in zip(slots[depth],left))):
            rest=tuple(tuple(x-y for x,y in zip(row,c)) for row,c in zip(left,choice))
            weights=local(labels,tuple(map(sum,zip(*choice))))
            result.update(add(weights,v) for v in bounds(depth+1,rest))
        return result
    return bounds(0,tuple(counts))


def margins():
    raw=pp.pc.pinned()
    # Keep only total lost mass by sheet. Obtain profile totals independently
    # from omitted gatherings. Drop all unit keys before the optimizer.
    totals={}
    sizes={}
    for scope in ('train','validation'):
        view=json.loads(raw[scope])
        initial=Counter(view['initial']['counts'])
        d=view['deletions']
        sizes[scope]={k:initial.total()-sum(c['counts'].values()) for k,c in d['sheet'].items()}
        totals[scope]={k:initial-Counter(c['counts']) for k,c in d['gathering'].items()}
        del view,d
    hist=defaultdict(Counter)
    for k in sizes['train'].keys() | sizes['validation'].keys():
        hist[pp.group(k)][tuple(sizes[s].get(k,0) for s in ('train','validation'))]+=1
    out=[]
    for k,pairs in hist.items():
        u,v=(totals[s].get(k,Counter()) for s in ('train','validation'))
        labels=tuple(sorted(u+v))
        out.append((labels,tuple(tuple(x[p] for p in labels) for x in (u,v)),pairs))
    return out


def loose(counts,caps):
    histogram=Counter()
    for pair,n in caps.items():
        histogram[(sum(pair),)]+=n
    return (tuple(map(sum,zip(*counts))),),histogram


def extrema(points):
    return tuple(map(min,zip(*points))),tuple(map(max,zip(*points)))


def combine(blocks):
    # Marginal extrema sum across independent histograms. Simultaneous attainment
    # requires each local vector, separately for each target corner.
    lo=hi=ZERO
    low_ok=high_ok=True
    for x in blocks:
        a,b=extrema(x)
        lo=add(lo,a)
        hi=add(hi,b)
        low_ok &= a in x
        high_ok &= b in x
    return lo,hi,low_ok,high_ok


def joint_ranges(blocks):
    # Conditional maxima on other components if one component is maximized.
    maxima=combine(blocks)[1]
    out={}
    for i in range(len(maxima)):
        filtered=[]
        for b in blocks:
            peak=max(x[i] for x in b)
            filtered.append({v for v in b if v[i]==peak})
        out[i]=combine(filtered)[:2]
    return out


def evaluate():
    simple=[]
    exact=[]
    for labels,c,cap in margins():
        a=possibilities(labels,*loose(c,cap))
        b=possibilities(labels,c,cap)
        assert b<=a
        simple.append(a)
        exact.append(b)
    return simple,exact


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('requires checks enabled')
    for kind,blocks in zip(('pooled','split'),evaluate()):
        print(kind,combine(blocks))
        if not combine(blocks)[3]:
            print(joint_ranges(blocks))
