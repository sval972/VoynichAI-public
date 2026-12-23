"""Existing aggregate margins and synthetic controls only. No manuscript row loader."""
from collections import Counter
from itertools import combinations, combinations_with_replacement, permutations, product
from math import ceil
from pathlib import Path
import json


def profile(word):
    return tuple(sorted(Counter(word).values(), reverse=True))


def inventory(panels):
    maximum = Counter()
    for rows in panels:
        maximum |= Counter(rows)
    return sum(maximum.values())


def aggregate_bounds(witness, mode):
    root = Path('results')
    prior = json.loads((root/'E2315'/f'producer_{witness}.json').read_bytes())
    counts = json.loads((root/'E2316'/f'producer_{witness}.json').read_bytes())['roster_'+mode]['pages']
    counts = {p:r['captions'] for p,r in counts.items()}
    result = {}
    for tag,feature in [('length',len),('multiplicities',profile)]:
        floor = Counter()
        for group in prior.values():
            k = len(group['pages'])
            for q in group['measurements'][mode].values():
                group_count, one_copy = Counter(), Counter()
                for item,n in q['optimal_inventory'].items():
                    key = feature(item)
                    group_count[key] += n
                    one_copy[key] = max(one_copy[key], n)
                for key, volume in group_count.items():
                    floor[key] = max(floor[key], ceil(volume/k), one_copy[key])
                    for page,miss in zip(group['pages'],q['per_page'],strict=True):
                        floor[key] = max(floor[key],counts[page]-miss-(group_count.total()-volume))
        result[tag] = sum(floor.values())
    # The size of a single collection is an independent lower bound.
    return dict(clear=counts, missing=194-sum(counts.values()),**result,
                clear_lower=max(max(counts.values()),*result.values()),
                physical_lower=max(30,*result.values()),
                upper=max(30,prior['all_eight']['measurements'][mode]['1']['required_entries']))


def remap(panel, key):
    return [tuple(sorted(key[x] for x in row)) for row in panel]


def exact_pair(a,b,alphabet):
    x=Counter(remap(a,dict(zip(alphabet,alphabet))))
    return max((x & Counter(remap(b,dict(zip(alphabet,p))))).total() for p in permutations(alphabet))


def verified_pair_upper(a,b):
    shared=(Counter(map(profile,a)) & Counter(map(profile,b))).total()
    for x,y in ((a,b),(b,a)):
        dx=Counter(s for w in x for s in set(w))
        dy=Counter(s for w in y for s in set(w))
        if dx:
            shared=min(shared,len(x)-max(dx.values())+max(dy.values(),default=0))
    return shared


def naive_list_size(a,b,alphabet):
    # Independent oracle enumerates matched physical slots, and only then
    # searches for a single permutation agreeing at all selected slot pairs.
    for n in reversed(range(min(len(a),len(b))+1)):
        for left in combinations(a,n):
            for right in permutations(b,n):
                for p in permutations(alphabet):
                    keys=dict(zip(alphabet,p))
                    if all(Counter(i)==Counter(keys[s] for s in j) for i,j in zip(left,right)):
                        return len(a)+len(b)-n


def controls():
    alphabet='abc'
    captions=['aa','ab','bc','ac','cc']
    panels=list(combinations_with_replacement(captions,2))
    for a,b in product(panels,repeat=2):
        overlap=exact_pair(a,b,alphabet)
        true_size=naive_list_size(a,b,alphabet)
        assert true_size==len(a)+len(b)-overlap
        assert len(a)+len(b)-verified_pair_upper(a,b)<=true_size
        assert inventory([list(map(profile,a)),list(map(profile,b))])<=true_size
    # The same 30 latent items are used with independently renamed signs,
    # permuted slots, reversed letters and missing captions.
    source=[(i%6,(i//6+2)%6) for i in range(30)]
    panels=[]
    for i,n in enumerate([9,8,7,19,12,22,13,9]):
        ordered=[source[(7*j+i)%30] for j in range(n)]
        key={j:(j+i+1)%6 for j in range(6)}
        panel=[tuple(key[x] for x in reversed(w)) for w in ordered]
        assert Counter(remap(panel,{v:k for k,v in key.items()})) <= Counter(map(tuple,map(sorted,source)))
        panels.append(panel)
    assert inventory([list(map(profile,p)) for p in panels])<=30
    # Equal lengths and profiles. Every first-panel bag contains vertex 0,
    # while each second-panel vertex occurs in at most two bags.
    a=[(0,1+i%10) for i in range(22)]
    b=[(1+i%10,1+(i+1)%10) for i in range(10)]+[(11+i,12+i) for i in range(9)]
    upper=verified_pair_upper(a,b)
    assert upper==2 and 22+19-upper==39
    small_a=['ab','ab'];small_b=['ab','ac']
    assert exact_pair(small_a,small_b,alphabet)==1
    return dict(exhaustive_pairs=len(list(combinations_with_replacement(captions,2)))**2, true_list_size=30,
                incompatible_sizes=[22,19],profile_only=22,matching_upper=upper,list_lower=39)


if __name__=='__main__':
    report=dict(controls=controls(),released={w:{m:aggregate_bounds(w,m) for m in ('joined','single')}
                                            for w in ('AGREE','IT','ZL')})
    Path('results/preparation/private_panel_bounds.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))

