"""Portable deterministic offer and grade tests. Inputs are entirely invented."""
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.phase1_b3_grades import grade
from tools.phase1_b3_offers import read_one,train
from tools.phase1_b3_replay import replay
from src.statistics.campaign_calibration import FULL,PMFS


def invented(offset):
    stats={str(i):({"x":1.} if i in PMFS else {str(n):0. for n in range(6)} if i==13 else float(offset))
           for i in range(1,28)}
    return dict(lines=3000,groups=40,openings=120,predictive_support={"25":{"groups":22}},
                statistics=stats,omissions=[dict(stats) for _ in range(4)])


def write(p,obj):
    raw=json.dumps(obj,sort_keys=True,allow_nan=False).encode()
    p.write_bytes(raw)
    return sha256(raw).hexdigest()


def threshold(folder,missing=False,repeat=False):
    calls={};bridge={};anchors="abcdef"
    for i in range(10):
        for arm in ("full","true_absent","wrong_absent"):
            roster=[f for f in anchors if (arm!="true_absent" or f!="a") and
                    (arm!="wrong_absent" or f!=anchors[1+i%5])]
            ids={f:sha256(f"{i}/{arm}/{f}".encode()).hexdigest()[:12] for f in roster}
            # One true-absent tie counts as a false acceptance.
            hit=([roster[0],roster[1]] if i==0 else []) if arm=="true_absent" else ["a"]
            ev={ids[f]:dict(scores=[0. if f in hit else 2.]*5,band=.1,setting="x") for f in roster}
            c=dict(evidence=ev,accepted=sorted(ids[f] for f in hit),reason=None,margin=.1,
                   status="tie" if len(hit)==2 else "separated" if hit else "refusal")
            if missing and i==9 and arm=="true_absent":
                c=dict(status="unassessable",accepted=[],reason="interrupted file",evidence={})
            ident=f"{i}_{arm}"
            calls[ident]=c
            bridge[ident]=dict(work="invented",truth="a",index=i,truth_setting="fixed",arm=arm,witness="IT",
                panel="full",version="joint",method="fixed",book="one" if repeat else str(i),
                candidates={v:f for f,v in ids.items()},settings={v:{"x":"fixed"} for v in ids.values()})
    write(folder/"commitment.json",dict(calls=write(folder/"calls.json",calls),
          bridge=write(folder/"bridge.json",bridge),rows=len(calls)))
    graded=grade(folder)
    replay(folder,graded,expected_slots=list(range(10)))
    row=next(iter(graded.values()))
    assert row["slot_mark"]== (not missing) and row["distinct_book_mark"]==(not missing and not repeat)
    assert row["false_absent"]==1 and len(row["slots"])==30
    return [row["false_absent"],row["all_ten_absent_assessed"],row["distinct_book_mark"]]


def main():
    a,b=invented(0),invented(1)
    bank={"local3":{"s":[a,a]},"local7":{"r":[b,b]}}
    model=train(bank,{"local3":[a],"local7":[b]},"IT",FULL)
    def call(q,m=model):return read_one(q,bank,m,"IT","full")
    assert call(a)["accepted"]==["local3"]
    assert call(a,{**model,"bands":{}})["status"]=="unassessable"
    damaged=deepcopy(a);damaged["omissions"][1].pop("16")
    assert call(damaged)["status"]=="unassessable"
    assert call(invented(3))["status"]=="refusal"
    with TemporaryDirectory(dir=Path.cwd()) as temp:
        d=Path(temp)
        return {"complete":threshold(d),"missing":threshold(d,missing=True),"duplicate":threshold(d,repeat=True)}


if __name__=="__main__":print(json.dumps(main(),sort_keys=True))
