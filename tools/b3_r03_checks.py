"""Portable invented reference regressions, compared directly to unmodified r02."""
from copy import deepcopy
import json
from unittest.mock import patch

from tools import phase1_whole_work_reader as reader
from tools.b3_r03_centroid import ReferenceCentroids, original_centroid
from tools.phase1_b3_offers import read_one, train
from src.statistics.campaign_calibration import FULL, FIT, PMFS


def sample(x):
    stats = {str(k):({"x":x,"y":1-x} if k in PMFS else x) for k in range(1,28)}
    stats["13"]={str(j):x for j in range(6)}
    return dict(statistics=stats,omissions=[deepcopy(stats) for _ in range(4)],
                lines=3000,groups=70,openings=144,predictive_support={"25":{"groups":20}})


def checks():
    a,b = sample(.5),sample(.75)
    def compare(label, refs, query, reason=None, status=None, duplicate_setting=False):
        records = {str(i):(None if p is None else {"profiles":{"IT":{"joint":deepcopy(p)}}})
                   for i,p in enumerate(refs)}
        rows = [{"sig":key,"stage":"reference"} for key in records]
        def run():
            ref = [p["profiles"]["IT"]["joint"] if p else None for p in records.values()]
            bank = {"a":{"x":ref[:2]},"b":{"y":ref[2:]}}
            if duplicate_setting:
                bank["a"]["z"]=ref[:2]
            model = train(bank,{"a":[a],"b":[b]},"IT",FULL)
            return model,read_one(query,bank,model,"IT","full")
        expected = run()
        memo = ReferenceCentroids(rows,records)
        with patch.object(reader,"centroid",memo):
            assert expected==run(),label
        call = expected[1]
        if reason: assert call["reason"]==reason,(label,call)
        if status: assert call["status"]==status,(label,call)
        return (label,call["status"])
    bad = deepcopy(a)
    bad["omissions"].pop()
    missing = deepcopy(a)
    missing["statistics"][str(next(iter(FIT)))]=None
    omission = deepcopy(a)
    omission["omissions"][0]["16"]=None
    outcomes = dict([
        compare("missing book",[None,a,b,b],a,"incomplete reference bank"),
        compare("incomplete reference",[bad,a,b,b],a,"incomplete reference bank"),
        compare("missing fit measure",[missing,a,b,b],a,status="unassessable"),
        compare("missing omission measure",[a,a,b,b],omission,status="unassessable"),
        compare("equal setting costs",[a,a,b,b],a,status="unassessable",duplicate_setting=True),
        compare("admitted family tie",[a,a,a,a],a,status="tie"),
        compare("ordinary release",[a,a,b,b],a,status="separated")])
    books={str(i):{"profiles":{"IT":{"joint":sample(.5+i/160)}}} for i in range(130)}
    rows=[dict(stage="reference",sig=s) for s in books]
    memo=ReferenceCentroids(rows,books)
    views=[r["profiles"]["IT"]["joint"] for r in books.values()]
    for v in ([views[0],views[1]], [views[1],views[0]], [views[0],views[0]]):
        assert memo(v)==original_centroid(v)
    assert len(memo.cached)==3
    for v in views:
        assert memo([v])==original_centroid([v])
    assert len(memo.cached)==128 and (id(views[0]),) not in memo.cached
    assert memo([views[0]])==original_centroid([views[0]])
    def must_fail(fn, error):
        try: fn()
        except error: return
        raise AssertionError("operation passed")
    must_fail(lambda:memo([a]),ValueError)
    must_fail(lambda:views[0]["omissions"].pop(),TypeError)
    must_fail(lambda:views[0]["statistics"].update({"1":9}),TypeError)
    must_fail(lambda:memo([views[0]]).clear(),TypeError)
    return dict(outcomes=outcomes,reorder_duplicate=True,eviction=True,
                immutable=True,nonreference_rejected=True)


if __name__=="__main__":
    print(json.dumps(checks(),sort_keys=True))
