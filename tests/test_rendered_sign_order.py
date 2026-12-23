import numpy as np
from src.statistics.rendered_sign_order import EdgeScore, READINGS, group


def test_exact_expected_pair_counts_and_unchanged_internal_weight():
    words = [[(c,c*2,c*3) for c in w] for w in ["ab","ab","ba","ba"]]
    models = {v:EdgeScore(["ab","ba"]*4) for v in READINGS}
    r=group(words,models,14,True,63)
    s=models["FG_FSG"].weight
    assert abs(r["FG_FSG"]["expected"]-sum(s(a,b) for a in "ab" for b in "ab"))<1e-12
    assert r["ZL_EVA"]["inside_edges"]==8 and r["IT_EVA"]["inside_edges"]==16
    assert r["FG_FSG"]["actual"]>r["FG_FSG"]["expected"]


def test_distinct_width_templates_cannot_exchange():
    words=[[("a","a","a"),("b","b","b")],[("b","bb","b"),("a","a","a")]]
    models={v:EdgeScore(["ab","ba"]) for v in READINGS}
    for r in group(words,models,4,True,31).values():
        assert r["movable"]==0 and np.allclose(r["null"],r["actual"])
