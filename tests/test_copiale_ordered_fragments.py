from itertools import product
from src.statistics.copiale_ordered_fragments import fragments, placements, best_match, score


def test_unknown_runs_endpoints_and_nonoverlap():
    assert fragments(["k","z","k","k","x"],{"k":"e","x":""})==[(0,1,"e"),(2,4,"ee")]
    runs=[(0,2,"ab"),(3,5,"ba")]
    for audit in (False,True):
        assert best_match(runs,"aba",5,audit)==2
        assert best_match(runs,"abba",5,audit)==4
        assert best_match(runs,"babax",5,audit)==0
    assert placements("xaba",(0,3,"aba"),3)==[]


def test_reverse_scorer_and_single_run_abstention():
    for target in map("".join,product("ab",repeat=5)):
        for left,right in product(("a","ab","ba","b"),repeat=2):
            r=[(1,2,left),(3,4,right)]
            assert best_match(r,target,5,False)==best_match(r,target,5,True)
    rows=[(p,list("abcde")) for p in (1,1,2,2)]
    preds=[[(0,5,s)] for s in ("abcde","bcdef","vwxyz","zyxwv")]
    result=score(rows,preds,["abcde","bcdef","vwxyz","zyxwv"],True)
    assert all(z["integrity"]==1 and z["foil_integrity"]==0 for z in result["held"].values())
