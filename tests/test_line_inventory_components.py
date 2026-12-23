from fractions import Fraction
from itertools import permutations,product,combinations
from collections import defaultdict
from src.statistics.line_inventory_components import geometry,group,components,assess,verdict
from src.statistics.local_conflict_chance import cell


def brute(lines,mode):
    slots=defaultdict(list)
    for r,ws in enumerate(lines):
        for i,w in enumerate(ws):slots[cell(i,ws,mode)].append((r,i))
    buckets=list(slots.values());sums=[0,0];draws=0
    for layout in product(*[list(permutations([lines[r][i] for r,i in b])) for b in buckets]):
        seq=[list(ws) for ws in lines]
        for b,values in zip(buckets,layout):
            for (r,i),v in zip(b,values):seq[r][i]=v
        for ws in seq:
            for x,y in combinations(ws,2):
                a,b=sorted((x,y),key=len)
                sums[0]+=len(a)==len(b) and sum(c!=d for c,d in zip(a,b))==1
                sums[1]+=len(b)==len(a)+1 and any(b[:j]+b[j+1:]==a for j in range(len(b)))
        draws+=1
    return [Fraction(s,draws) for s in sums]


def test_expected_duplicates_directions_and_edges():
    lines=[["ab","ab","ac","a"],["ab","aa","a","aa"],["ad","zz","ac"]]
    a=geometry(lines);b=geometry(lines,True)
    assert a==b
    for mode in ("WIDTH","ENDS"):assert a[1][mode]==brute(lines,mode)


def test_singleton_and_page_reset():
    x=group([["a","ab"],["xy","zz"]],["a","b"],True)
    assert x["observed"]==[0,1] and x["expected"]["WIDTH"]==["0","1"]


def test_distinguish_inventory_from_placement_and_cancellation():
    placed=[["ab","ac"],["xy","xz"]]
    crossed=[["ab","xz"],["xy","ac"]]
    empty=[["fa","rw"],["ho","lj"]]
    def g(lines):return group(lines,["p","p"],False)
    a,b,c=map(g,(placed,crossed,empty))
    def decision(o,d):
        r={"actual":o,"PAGE":[d]*19,"EDIT":[d]*19}
        book={str(k):r for k in range(43)};view={"assessment":assess(book)}
        return verdict({"ZL_EVA":view,"IT_EVA":view})
    assert decision(a,b)=="PLACEMENT_DOMINATES"
    assert decision(a,c)=="BOTH_CONTRIBUTE"
    # Both first words share the same target and are always a substitution away.
    universal=g([["ab","ac"],["ab","ac"]])
    assert decision(universal,c)=="INVENTORY_DOMINATES"
    assert decision(a,a)=="RAW_FLOOR_OPEN"
    assert components(a,[b]*19,"WIDTH",0)==[1.,0.,1.,-1.]
