"""Exact two-line illustrations, separate from the frozen seed challenge."""
from itertools import product
from pathlib import Path
import json
from random import Random
import sequential_print_feasibility as seq
from book_iii_side_key import representatives

def main():
    cells,(known,wide,swapped),uncertain,_,_=seq.sources()
    names=sorted({w for c in cells for ws in c.values() for w in ws})
    literal=[{w for ws in c.values() for w in ws} for c in cells]
    rng=Random(317)
    result={}
    # First example where one zero intersection rules out every start pair.
    for n in range(4,14):
        candidates=[list(reversed(range(n)))] + [rng.sample(range(n),n) for _ in range(8)]
        for perm in candidates:
            origins=[perm.index(i) for i in range(n)]
            def fails(s,t,stock):
                return any(not (stock[(s+i)%132]&stock[(t+j)%132]) for i,j in enumerate(origins))
            if any(not fails(s,t,stock) for stock in (wide,swapped)
                   for s,t in product(range(132),repeat=2)):
                continue
            # Independent audit: look up literal string sets, skip any uncertain
            # column, require an empty intersection among confirmed pairs alone.
            checked=0
            for swap in (False,True):
                def physical(i):
                    c=i%132
                    return 73-c if swap and c in (36,37) else c
                for s,t in product(range(132),repeat=2):
                    pairs=[(physical(s+i),physical(t+perm.index(i))) for i in range(n)]
                    assert any(a not in uncertain and b not in uncertain and
                               literal[a].isdisjoint(literal[b]) for a,b in pairs)
                    checked+=1
            # The same n distinct types repeated in the same order are possible.
            proof=representatives({i:known[i] for i in range(n)})
            assert proof is not None
            mapped=[names[proof[i]] for i in range(n)]
            assert len(set(mapped))==n and all(w in literal[i] for i,w in enumerate(mapped))
            result=dict(first=list(range(n)),impossible_second=perm,
                        heading_start_pairs_checked=checked, fitting_second=list(range(n)),
                        fitting_starts=[0,0], fitting_carriers=mapped)
            break
        if result:
            break
    print(result)
    Path('results/feasibility/book_iii_two_line_certificate.json').write_text(
        json.dumps(result,indent=2)+'\n','utf8')

if __name__=='__main__':
    main()
