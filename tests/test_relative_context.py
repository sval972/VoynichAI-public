from math import log2
import pytest
from src.statistics import relative_context as rc


def record(text,i=0,page="p",fold=0):
    return dict(page=page,group=page,fold=fold,locus=str(i),start=i,text=text)


def test_transfer_and_opposite_known_truth():
    records=[record(f"{w} {h}",i) for i,(w,h) in enumerate([("cat","aaa"),("cot","bbb")]*20)]
    for audit in (False,True):
        fit=rc.Fit(records,audit)
        pred=fit.forecast("cate","first",3)
        b,r,c=pred["vectors"]
        assert pred["responsive"] and len(pred["selected"])==1
        assert r[0]>b[0]>c[0] and c[1]>b[1]>r[1]
        assert log2(r[0]/c[0])>.01 and log2(r[1]/c[1])<-.01
        assert len(pred["selected"][0]["related_indices"])==len(pred["selected"][0]["control_indices"])==20
        assert fit.forecast("cate","first",4)["selected"]==[]


def test_all_matched_constraints_and_multiple_donor_directions():
    records=[record("cat aaa",1),record("cot bbb",2),record("caste bbb",3),record("crude aaa",4),
             record("cat zzz",5,"else"),record("cat xxx",6,"else"),record("cot xxx",7,"else")]
    yes=rc.Fit(records).forecast("cate","first",3)
    no=rc.Fit(records,True).forecast("cate","first",3)
    assert yes==no
    assert len(yes["selected"])==2 and yes["unmatched_related_occurrences"]==2
    assert not yes["responsive"] and yes["vectors"][1]==yes["vectors"][2]


def test_source_role_familiar_and_unsupported():
    rows=[record("cat aaa",1,"one",0),record("cot bbb",2,"one",0),record("cate aaa",1,"two",1),
          record("cot bbb",2,"two",1)]
    folds=rc.evaluate(rows)
    assert folds==rc.evaluate(rows,True)
    out=rc.assess(folds)
    assert out["status"]=="INSUFFICIENT_SUPPORT" and "tests" not in out
    assert [i["status"] for i in folds[1]["items"]]==["SUPPORTED","NO_SUCCESSOR","FAMILIAR","NO_SUCCESSOR"]


@pytest.mark.parametrize("truth,expected",[("a","POSITIVE"),("b","NEGATIVE")])
def test_supported_complete_prediction_decisions(truth,expected):
    fit=rc.Fit([record(w) for w in ["cat aaa","cot bbb"]*8])
    pred=fit.forecast("cate","first",3)
    items=[dict(status="SUPPORTED",group=str(i%25),target=truth,forecast="q",word=str(i%60)) for i in range(250)]
    assert rc.assess([dict(forecasts={"q":pred},items=items)])["status"]==expected
