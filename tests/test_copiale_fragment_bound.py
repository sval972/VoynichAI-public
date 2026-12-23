from collections import Counter
from itertools import combinations
from time import monotonic
from tools.copiale_fragment_minimum import solve,simplify
from tools.copiale_fragment_collision import group,certificates


def test_exchanging_counts_and_nonconverse():
    rows=[(1,Counter(x=1,y=1,z=2)),(1,Counter(x=2,y=2,z=1))]
    def target(mapping):
        return [sum(r[w] for w in mapping if mapping[w]=='L') for _,r in rows]
    assert target(dict(x='L',y='R'))==target(dict(x='R',y='L'))
    assert target(dict(x='L',z='R'))!=target(dict(x='R',z='L'))
    # All observed columns are distinct; a simultaneous reassignment still preserves totals.
    rows=[(1,Counter(a=1,c=1)),(1,Counter(b=1,c=1))]
    assert target(dict(a='L',b='L',c='R'))==target(dict(a='R',b='R',c='L'))


def test_hitting_set_exhaustively():
    for masks in ([3,6,5],[7,1,6],[3,12,7,5],[2,2,6],[1,2,4,8]):
        masks=simplify(masks)
        for k in range(5):
            expected=any(all(any(m & (1<<i) for i in chosen) for m in masks)
                         for n in range(k+1) for chosen in combinations(range(4),n))
            result=solve(masks,k,monotonic()+2,[0])
            assert (result is not None)==expected
            if result is not None: assert len(result)<=k and all(any(m & (1<<j) for j in result) for m in masks)
