"""Independent exact minimum via memoized residual set cover. No optimizer tolerance."""
import json
from functools import lru_cache
from itertools import combinations
from tools.copiale_fragment_collision import get_rows, SOURCE, DEST, serialize


def exact(columns):
    # Each obligation is a set of actual row positions that could distinguish a pair.
    constraints=set()
    for a,b in combinations(sorted(set(columns)),2):
        constraints.add(frozenset(i for i in range(len(a)) if a[i]!=b[i]))
    smallest=[]
    for c in sorted(constraints,key=lambda x:(len(x),sorted(x))):
        if all(not s.issubset(c) for s in smallest):smallest.append(c)
    cover=[sum(1<<j for j,c in enumerate(smallest) if row in c) for row in range(len(columns[0]))]
    @lru_cache(None)
    def feasible(left,budget):
        if not left:return True
        if not budget:return False
        rest=[i for i in range(len(smallest)) if left>>i&1]
        # One row cannot cover two obligations with disjoint permissible row sets.
        taken=set()
        packed=0
        for i in rest:
            if taken.isdisjoint(smallest[i]):
                packed+=1
                taken.update(smallest[i])
        if packed>budget:return False
        candidates=sorted({left & ~cover[r] for r in smallest[rest[0]]},key=int.bit_count)
        visited=[]
        for state in candidates:
            if any(prev & state == prev for prev in visited):continue
            if feasible(state,budget-1):return True
            visited.append(state)
        return False
    all_left=(1<<len(smallest))-1
    return feasible(all_left,29),feasible(all_left,30),feasible.cache_info().currsize


if __name__=='__main__':
    best=json.loads((DEST/'20261203_copiale_minimum.json').read_bytes())
    d=json.loads(SOURCE.read_bytes())
    rows,receipt=get_rows()
    result={}
    for h in ('0','1'):
        idx=[i for i,(page,_) in enumerate(rows) if page%2==int(h)]
        vectors=[tuple(rows[i][1][code] for i in idx) for code in d['inventory']]
        chosen=best[h]['rows']
        assert set(chosen)<=set(idx)
        projected={tuple(rows[i][1][code] for i in chosen) for code in d['inventory']}
        assert len(projected)==len(set(vectors)) and len(set(chosen))==30
        sub29,sub30,states=exact(vectors)
        assert not sub29 and sub30
        result[h]=dict(exists_at_29=sub29,exists_at_30=sub30,verified_rows=len(chosen),states=states)
    print(result)
    (DEST/'20261203_copiale_minimum_replay.json').write_bytes(serialize(result))
