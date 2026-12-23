from collections import Counter
from itertools import product
from src.statistics import expansion_endpoint_codes as study


def test_matching_and_dual_against_brute_force():
    labels=("h","j","k");codes=("a","b","c")
    for shift in range(12):
        weights={h:{c:(i*7+j*3+shift*(1+i*j))%5 for j,c in enumerate(codes)} for i,h in enumerate(labels)}
        actual,proof=study.assignment(weights)
        expected=max(sum(weights[h].get(c,0) for h,c in zip(labels,t)) for t in product((*codes,None),repeat=3)
                     if len([c for c in t if c])==len({c for c in t if c}))
        assert sum(weights[h][c] for h,c in actual.items())==expected
        assert proof["cost"]==proof["dual"]


def test_indel_only_and_literal_unicode():
    x=["a","aa","b","ab","é","e\u0301","aa"];y=["q","q","b","d","é","é","p"]
    a=study.observations(x,y,False)
    assert a==study.observations(x,y,True)
    assert a["a","aa","q"]==1 and a["a","aa",""]==1
    assert ("é","e\u0301","é") not in a


def test_opposite_capacity_and_held_identity():
    for truth,outcome in (("literal","LITERAL_NINETY"),("surrogate","RELABELING_RESTORES_NINETY"),("crowded","EVEN_RELABELING_BELOW_NINETY")):
        pages={};folds={}
        for p in range(24):
            label="aa" if truth=="literal" else "zz"+str(p%3) if truth=="crowded" else "zz"
            pages[str(p)]=Counter({("a","aa",label):5,("b","bb",""):5});folds[str(p)]=p%5
        r=study.evaluate(pages,folds)
        assert r["outcome"]==outcome
    d=study.evaluate({"p":Counter({("a","aa","a"):1}),"q":Counter()},{"p":0,"q":1})
    assert d["outcome"]=="SPARSE"
