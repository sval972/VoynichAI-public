"""Audit attached aggregate margins only. No packages, positions, readings or image methods."""
from collections import Counter
from hashlib import sha256
from itertools import accumulate, product, combinations
import json
from pathlib import Path

BASE = Path('results/feasibility/allen_20261130')


def load(name, pin):
    raw = (BASE / name).read_bytes()
    assert sha256(raw).hexdigest() == pin
    return json.loads(raw)


def support():
    data = load('coverage.json','14e17c72e4a8820b6859ff128b4d6ebad870da6a2565c3a8977f456538b4e253')['counts']['machine']
    p,w = (data[s] for s in ('control_position','witness_address'))
    for m in (p,w):
        assert len(m['sets_per_leaf'])==m['leaves']
        assert sum(m['sets_per_leaf'].values())==m['repeat_sets']
        assert 2*m['repeat_sets']<=m['repeated_sites']<=m['sites']
        assert m['forms']-1+m['largest_word_sets']<=m['repeat_sets']<=m['forms']*m['largest_word_sets']
        assert m['cross_line_sets']<=m['repeat_sets']
    assert all(n<=w['sets_per_leaf'][key] for key,n in p['sets_per_leaf'].items())
    assert [p[k] for k in ('sites','repeat_sets','cross_line_sets','repeated_sites','forms','largest_word_sets')]==[1630,209,190,602,88,11]
    lost=w['repeat_sets']-p['repeat_sets']
    crossloss=w['cross_line_sets']-p['cross_line_sets']
    excess=w['repeated_sites']-p['repeated_sites']-2*lost
    assert (lost,crossloss,excess)==(15,15,21)
    print('upstream unchanged cross sets at least',p['cross_line_sets']-excess)
    same=p['repeat_sets']-p['cross_line_sets']
    assert same==19
    print('cross site interval',2*p['cross_line_sets'],p['repeated_sites']-2*same)
    print('form upper sites',p['repeated_sites']-2*(p['repeat_sets']-p['largest_word_sets']))

    # Same nested intervals as the published collation, keeping gaps in place.
    ends=[8,16,24,32,40,48,56,66,68,70,72,74,84,86,90,92,96,98,102,116]
    leaves = {int(k[1:]):v for k,v in p['sets_per_leaf'].items()}
    assert len(leaves)==31 and all(v>0 for v in leaves.values())
    sheets,quires=Counter(),Counter()
    for n,count in leaves.items():
        q=next(i for i,r in enumerate(ends,1) if n<=r)
        start=1 if q==1 else ends[q-2]+1
        sheets[q,min(n-start,ends[q-1]-n)]+=count
        quires[q]+=count
    # Independently collapse complete development pairs only. Each remaining
    # development leaf is by construction the sole represented half of a sheet.
    records=load('sheet_roster.json','e08ab6906a88fc81ec1ff9eed8f29282f8d53908ae17adfd0c631c5e9b867a0b')['roster']
    rem=leaves.copy()
    checks=[]
    for r in records:
        a,b=r['leaves']
        count=rem.pop(a,0)+rem.pop(b,0)
        if count:
            checks.append(count)
            assert min(i for i,x in enumerate(ends,1) if b<=x)==r['quire']
    assert sorted(checks+list(rem.values()))==sorted(sheets.values())
    assert sum(quires.values())==sum(sheets.values())==209
    for q in sorted(quires):
        print('quire, sheets sorted, total',q,sorted(v for (j,_),v in sheets.items() if j==q),quires[q])
    return leaves,sheets,quires


def minimum(sizes,k,budget):
    costs=sorted(v-k+1 for v in sizes if v>=k)
    return sum(n>budget for n in accumulate(costs))


def frontier(sizes,budget):
    # All exact allocations, retain only distinct aggregate states.
    dp={(0,0,0)}
    for n in sizes:
        dp={(lost+d,a+int(n>d),b+int(n>d+1))
            for lost,a,b in dp for d in range(min(n,budget-lost)+1)}
    z={(a,b) for lost,a,b in dp if lost==budget}
    assert [min(x) for x in zip(*z)]==[minimum(sizes,k,budget) for k in (1,2)]
    return sorted((a,b) for a,b in z if not any(i<=a and j<=b and i+j<a+b for i,j in z))


def matching_floor(sizes, surviving, cap):
    # A cover with i physical vertices must pay for all remaining sets
    # with form vertices. Parallel incidences cost against both capacities.
    top=[0,*accumulate(sorted(sizes,reverse=True))]
    return min(i+max(0,(surviving-s+cap-1)//cap) for i,s in enumerate(top))


def verify():
    for weights in product(range(3),repeat=6):
        rows=[sum(weights[j::2]) for j in range(2)]
        cap=max(sum(weights[i:i+2]) for i in (0,2,4))
        if not cap:
            continue
        edges=[(k%2,k//2) for k,v in enumerate(weights) if v]
        exact=max(k for k in range(3) for candidate in combinations(edges,k)
                  if all(len(set(x))==k for x in zip(*candidate)))
        for extra in product(range(3),repeat=2):
            original=[v+k for v,k in zip(rows,extra)]
            assert matching_floor(original,sum(weights),cap)<=exact
    for sizes in product(range(1,5),repeat=3):
        for budget in range(sum(sizes)+1):
            left=[r for r in product(*(range(x+1) for x in sizes)) if sum(r)==sum(sizes)-budget]
            for k in range(1,6):
                assert minimum(sizes,k,budget)==min(sum(x>=k for x in r) for r in left)
    leaf,sheet,quire=support()
    for label,v in [('leaves',leaf),('sheets',sheet),('quires',quire),
                    ('without Q20',{s:c for s,c in sheet.items() if s[0]!=20}),
                    ('outside Q13+20',{s:c for s,c in sheet.items() if s[0] not in (13,20)})]:
        sizes=list(v.values())
        print(label, 'totals',len(sizes),sum(sizes),'min counts >=1,2,12 (remove 0/19/30)',
              [[minimum(sizes,k,b) for k in (1,2,12)] for b in (0,19,30)])
        print('joint minima after 19',frontier(sizes,19))
    assert frontier(list(sheet.values()),19)==[(14,14),(16,13),(19,12)]
    # Avoid double counting: losing a maximal form can take at most 11
    # additional sets. Robust 30-deletion row need not be sharp for actual words.
    assert sum(x*x for x in sheet.values())==3641
    for group in (sheet,quire):
        print('distinct physical/form matching floor at 190/179',
              [matching_floor(group.values(),n,11) for n in (190,179)])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError
    verify()
