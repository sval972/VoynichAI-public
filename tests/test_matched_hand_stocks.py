from collections import Counter
from itertools import combinations

from tools.hand_stock_audit import check
from tools.hand_stock_study_r02 import packed
from tools.matched_hand_sampling import Space, test as exhaustive_counts
from tools.matched_hand_study import check_expansion, summarize, monotone_summary
from tools.matched_hand_verify import rank_subset
from tools.three_stock_bounds import fit


def test_samples():
    exhaustive_counts()
    rows=[dict(id=str(i),n=x) for i,x in enumerate([3,1,2,2,1,4,2,1])]
    for t in range(3,11):
        s=Space(rows,3,t)
        for i in range(s.size):
            assert rank_subset(rows,s.unrank(i))==i


def test_bounds_and_expansion():
    cc=Counter({"CK":3,"K":1,"So":2})
    counts={"raw":Counter({"chckh":3,"ckh":1,"sho":2}),"compound":cc}
    c=fit(cc)
    import json
    c=json.loads(packed(c))
    check(c,cc)
    check_expansion(counts,c)
    assert monotone_summary({"raw":[34,47],"compound":[32,44]})=={"raw":[34,44],"compound":[34,44]}
    assert monotone_summary({"raw":None,"compound":[31,42]})["raw"] is None
    import pytest
    with pytest.raises(AssertionError):
        check_expansion(dict(counts,raw=Counter({"x":6})),c)
    with pytest.raises(AssertionError):
        monotone_summary({"raw":[45,50],"compound":[39,44]})


def test_finite_criteria():
    rows=[dict(id=str(i),n=1,leaf="leaf",sheet="sheet",section=["S"]) for i in range(20)]
    data={r["id"]:{"raw":["a"]} for r in rows}
    sets={f"s{i+1:02}":[str(i)] for i in range(20)}
    direct={k:{"raw":[34,47],"compound":[33,44]} if i<16 else {"raw":None,"compound":[45,49]}
            for i,k in enumerate(sets)}
    result=summarize(direct,sets,rows,data)
    assert result["decisions"]["both_above_33"]["demonstrated"]==16
    assert result["decisions"]["both_cover_44"]["criterion_met"]
    assert result["decisions"]["compound_above_44"]["demonstrated"]==4
    assert len(result["overlap"])==190
    for k in list(sets)[:1]:direct[k]={"raw":[33,45],"compound":[33,45]}
    assert not summarize(direct,sets,rows,data)["decisions"]["both_cover_44"]["criterion_met"]


def test_exact_small_stock_model():
    # Single-unit types can be allocated to roles; with width two, at most
    # three distinct singleton words can coexist when all roles use empty.
    words="abcd"
    opts=[frozenset(r) for n in range(1,3) for r in combinations(["",*words],n)]
    from itertools import product
    feasible=set()
    for a,b,c in product(opts,repeat=3):
        feasible.add(frozenset(x+y+z for x,y,z in product(a,b,c) if len(x+y+z)==1))
    assert any(set("abc")<=f for f in feasible)
    assert not any(set(words)<=f for f in feasible)
