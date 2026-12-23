"""Exhaustive short-path reference for same-position repeat evidence."""

from collections import Counter
from functools import lru_cache
from itertools import accumulate, product

from src.statistics.common_repeat_alignment import shared_repeats
from src.statistics.optimal_edit_attribution import alignment_attribution


def literal_paths(left,right):
    a,b = ''.join(left),''.join(right)
    n,m = len(a),len(b)

    def moves(i,j):
        if i<n and j<m:
            same = a[i]==b[j]
            yield i+1,j+1,int(not same),(i,j) if same else None
        if i<n:
            yield i+1,j,1,None
        if j<m:
            yield i,j+1,1,None

    @lru_cache(None)
    def cost(i,j):
        return min((w+cost(x,y) for x,y,w,_ in moves(i,j)),default=0)

    def paths(i,j):
        if (i,j)==(n,m):
            yield frozenset()
            return
        for x,y,w,e in moves(i,j):
            if w+cost(x,y)==cost(i,j):
                for rest in paths(x,y):
                    yield rest | {e} if e is not None else rest

    return cost(0,0),list(paths(0,0))


def direct(left,right):
    cost,paths = literal_paths(left,right)
    ax,bx = [list(accumulate(map(len,words),initial=0)) for words in (left,right)]
    found = [Counter(),Counter()]
    possible = [{},{}]
    for edges in paths:
        seen = set()
        for i,a in enumerate(left):
            for j,b in enumerate(right):
                if a==b and all((ax[i]+k,bx[j]+k) in edges for k in range(len(a))):
                    possible[0].setdefault(i,set()).add(j)
                    possible[1].setdefault(j,set()).add(i)
                    if a in seen:
                        found[0][i] += 1
                        found[1][j] += 1
                    seen.add(a)
    outputs = []
    for words,counts,choices in zip((left,right),found,possible,strict=True):
        outputs.append([(i,counts[i],len(choices.get(i,()))) for i,w in enumerate(words) if w in words[:i]])
    return cost,len(paths),*outputs


def qualify():
    short = list(product(('a','b','aa','ab','ba'),repeat=2))+list(product('ab',repeat=3))
    tests = list(product(short,repeat=2))+[(('ab','ab'),('abab',)),(('ab','ab'),('ab','x','ab'))]
    edits,paths = 0,0
    for left,right in tests:
        expected = direct(left,right)
        assert shared_repeats(left,right)==expected==shared_repeats(left,right,True)
        old = alignment_attribution(''.join(left),''.join(right))
        assert (old['edit_distance'],old['optimal_alignment_paths'])==expected[:2]
        edits += expected[0]
        paths += expected[1]
    assert shared_repeats(('a','a'),('a','a','a'))==(1,3,[(1,3,2)],[(1,1,2),(2,2,1)])
    assert shared_repeats(('ab','ab'),('abab',))==(0,1,[(1,0,0)],[])
    return dict(status='PASS',source_payload_reads=0,exhaustive_alignments=len(tests),optimal_paths=paths,
                summed_edit_distance=edits,shared_event_counts_exact=True,one_sided_certainty_preserved=True,
                original_edit_attribution_cost_and_path_count_verified=True)
