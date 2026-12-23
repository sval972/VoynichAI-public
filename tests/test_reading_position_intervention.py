from collections import Counter
import numpy as np
from src.statistics import reading_position_intervention as study


def test_trace_survives_expansion_and_explicit_exclusions():
    w,trace,coded,target = study.render("AB","xy",{"A":"xx","B":"x"})
    assert trace == (("A",0),("A",1),("B",0)) and coded=="xxx"
    assert study.render("AB","xy",{"A":"x","B":""}) is None
    assert study.render("AB","xy",{"A":"x"}) is None


def test_width_and_merging_are_separable():
    def results(code):
        def form(word):
            return study.render(word,"".join(code[c] for c in word),code)
        a,b = Counter({form("AA"):20,form("BB"):20}),Counter({form("AB"):40})
        scores = np.array(study.score_cell([b,a],b,True))
        return scores[:,[0,2]]-scores[:,[1,3]]
    pure = results({"A":"ax","B":"by"})
    assert pure[0,0]>pure[1,0]+.1 and np.allclose(pure[1:],pure[1])
    merged = results({"A":"x","B":"x"})
    assert np.allclose(merged[0],merged[1]) and np.all(merged[1]>merged[2]+.4)
    assert np.allclose(merged[2],merged[3])


def test_group_intervals_do_not_promote_unsupported_matches():
    scores = [[1,.5,1,.5],[1,.5,1,.5],[.5,.5,.5,.5],[.5,.5,.5,.5]]
    rows = [dict(scores=scores,words=40)]*8
    assert study.evaluate(rows,1)["decision"]=="CONVERSION_REPRODUCES_GAP"
    assert study.evaluate(rows[:-1],1)["decision"]=="INSUFFICIENT"
