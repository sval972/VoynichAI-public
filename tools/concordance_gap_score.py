"""Freeze anonymous forecasts and assess the two prespecified disagreement populations."""
from collections import defaultdict
from fractions import Fraction as F
import json

from tools.concordance_dictionary import token
from tools.concordance_gap import roster
from tools.john_concordance import ROOT, manuscript

OUT = ROOT/"results/E2364"


def write(name,obj):
    data = (json.dumps(obj,sort_keys=True,indent=1)+"\n").encode()
    p = OUT/(name+".json")
    if p.exists() and p.read_bytes()!=data:
        raise ValueError("Previously frozen bytes differ: "+name)
    if not p.exists():
        p.write_bytes(data)


def decide(rows):
    tables,failures,support = {},{},True
    for name,rs in [("all",rows),("inside",[r for r in rows if r["inside"]])]:
        gs = defaultdict(list)
        for r in rs:
            gs[r["leaf"]].append(r)
        if len(rs)<25 or len(gs)<6:
            return dict(decision="unassessable",stratum=name)
        summary = {}
        for omit in [None,*sorted(gs)]:
            keep = [group for g,group in gs.items() if g!=omit]
            def accuracy(key):
                return sum(F(sum(r[key]==r["reference"] and r[key] is not None for r in group),len(group))
                           for group in keep)/len(keep)
            a,b,c = map(accuracy,("interpolated","rank","wrong"))
            summary["full" if omit is None else str(omit)] = [a,b,c,a-b,a-c]
        thresholds = [(0,F(1,2),"accuracy"),(3,F(15,100),"gain_rank"),(4,F(1,4),"gain_wrong")]
        failures[name] = [label for j,t,label in thresholds if all(v[j]<t for v in summary.values())]
        support &= all(all(v[j]>=t for j,t,_ in thresholds) for v in summary.values())
        tables[name] = {k:list(map(str,v)) for k,v in summary.items()}
    label = "support" if support else "clear_failure" if any(failures.values()) else "inconclusive"
    return dict(decision=label,failed=failures,rows=tables)


def prepare():
    OUT.mkdir(exist_ok=True)
    for book in ("01","05"):
        rows,geometry = roster(book)
        predictions = [dict(r,**{k:token(r[k]) for k in ("interpolated","rank","wrong")}) for r in rows]
        write("geometry_"+book,geometry)
        write("forecasts_"+book,predictions)
        for key,label in [("interpolated","support"),("rank","clear_failure")]:
            result = decide([dict(r,reference=r[key]) for r in predictions])
            write("control_"+book+"_"+key,result)
            if result["decision"]!=label:
                raise ValueError("Planted control failed")
        if book=="01":
            known = manuscript("01",reveal=True)
            graded = [dict(r,reference=token(known[tuple(r["verse"])][1][r["slot"]])) for r in predictions]
            result = decide(graded)
            write("calibration",graded)
            write("calibration_score",result)
            print(result["decision"],result["failed"],{k:table["full"] for k,table in result["rows"].items()})


if __name__=="__main__":
    prepare()
