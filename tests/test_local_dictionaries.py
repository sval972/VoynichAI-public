from collections import Counter
from itertools import product
import random

from src.statistics import local_dictionaries as loc


def test_paths_against_exhaustive_independent_retention():
    nodes=["a"*i for i in range(1,12)]
    edges=list(zip(nodes,nodes[1:]))
    for seed in range(6):
        rng=random.Random(seed)
        weights=[rng.randrange(1,6) for _ in edges]
        candidates=[]
        for bits in product((0,1),repeat=len(edges)):
            keep=[e for e,b in zip(edges,bits) if not b]
            if loc.families.is_star(keep):
                mask=sum(b<<i for i,b in enumerate(bits))
                candidates.append((sum(b*w for b,w in zip(bits,weights)),-mask))
        best,neg=min(candidates)
        assert loc.component_solution(edges,weights,False)==loc.component_solution(edges,weights,True)==(best,-neg)


def test_independent_known_dictionary_images():
    words=["a","ab","aba","baba"]
    def images(w):
        return {w}|{w[:i]+w[i+1:] for i in range(len(w))}|{
            w[:i]+s+w[i:] for i in range(len(w)+1) for s in "ab"}
    weights=[3,1,2]
    best=min(sum(n for i,n in enumerate(weights) if m[i]!=m[i+1])
             for m in product(*(images(w) for w in words)))
    cost,proof=loc.make_solver(False)(Counter(dict(zip(zip(words,words[1:]),weights))),True)
    assert cost==best==1 and len(proof)==1


def test_conditional_allocation_preserves_bins_and_is_reproducible():
    bins={(1,0):[1,3,4],(0,1):[0,2]}
    order=loc.allocation(bins,5,99)
    assert sorted(order)==list(range(5)) and order==loc.allocation(bins,5,99)
    for positions in bins.values():assert sorted(order[i] for i in positions)==positions
    assert [loc.band(i) for i in (2,5,6,9,10,22)]==[0,0,1,1,2,2]


def test_uplift_direction_rank_neutral_and_destination_influence():
    n=[100,100]
    for actual,other,status in [([0,0],[12,12],"PHYSICAL_GROUPS_MORE_CONSISTENT"),
                                ([12,12],[0,0],"PHYSICAL_CONFLICT_CONCENTRATION"),
                                ([12,12],[12,12],"UNRESOLVED_LOCALITY"),
                                ([0,0],[20,0],"UNRESOLVED_LOCALITY")]:
        result=loc.decision(actual,[other]*199,n)
        assert result["status"]==status
    assert loc.decision([10,10],[[10,10]]*199,n)["group_dictionaries_allow_ninety_all"]


def test_fixed_group_strata_refuse_without_endpoint():
    records=[dict(key=["p",str(i)],group="g"+str(i%43),
                  edges={v:[] for v in loc.VIEWS},words={v:4 for v in loc.VIEWS}) for i in range(679)]
    result=loc.evaluate(records,False,lambda j:None)
    assert result["outcome"]=="INSUFFICIENT_LOCALITY_SUPPORT" and "endpoints" not in result
