"""Freeze anonymous predictions; grade only after archived independent review."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import json
import sys
from tools.menota_bar_transfer import BOOKS,TRAIN,observe,panel,stratum
from tools.menota_restoration import ROOT,RAW

OUT=ROOT/"results/E2362"


def uid(obj):
    return sha256(json.dumps(obj,ensure_ascii=True,separators=(",",":")).encode()).hexdigest()


def write(path,value):
    data=(json.dumps(value,sort_keys=True,indent=1)+"\n").encode()
    if path.exists():
        if path.read_bytes()!=data:
            raise ValueError("Frozen file differs: "+str(path))
    else:
        path.write_bytes(data)


def records(fit,test):
    return [dict(id=uid(frame),leaf=leaf,pos=stratum(frame),local=uid(a),baseline=uid(b),
                 truth=None if y is None else uid(y)) for frame,leaf,y,a,b in panel(fit,test)]


def metrics(rows):
    strata=defaultdict(list)
    for r in rows:
        strata[r["pos"]].append(r)
    n=len(rows)
    a=F(sum(r["local"]==r["truth"] for r in rows),n)
    b=F(sum(r["baseline"]==r["truth"] for r in rows),n)
    expected=F(0)
    for group in strata.values():
        calls=Counter(r["local"] for r in group)
        truth=Counter(r["truth"] for r in group)
        expected+=F(sum(k*truth[s] for s,k in calls.items()),len(group)*n)
    return (a,b,expected,a-b,a-expected,F(sum(r["truth"] is None for r in rows),n))


def decide(rows):
    diff=[r for r in rows if r["local"]!=r["baseline"]]
    leaves=sorted({r["leaf"] for r in rows})
    table={str(k):metrics([r for r in rows if r["leaf"]!=k]) for k in [None,*leaves]}
    limits=[(0,F(65,100)),(3,F(8,100)),(4,F(8,100))]
    failed=[name for (i,v),name in zip(limits,("absolute","gain_position","gain_wrong"))
            if all(r[i]+r[-1]<v for r in table.values())]
    if len(rows)<60 or len(diff)<20 or len({r["leaf"] for r in diff})<8 or table["None"][-1]>F(1,5):
        result="unassessable"
    elif all(r[0]>=limits[0][1] and all(r[i]-r[-1]>=v for i,v in limits[1:]) for r in table.values()):
        result="support"
    elif failed:
        result="clear_failure"
    else:
        result="inconclusive"
    return {"decision":result,"failed_criteria":failed if result=="clear_failure" else [],
            "frames":len(rows),"leaves":len(leaves),"disagreements":len(diff),
            "disagreement_leaves":len({r["leaf"] for r in diff}),
            "missing":sum(r["truth"] is None for r in rows),
            "columns":["local","position","wrong_context","gain_position","gain_wrong","missing_rate"],
            "rows":{("full" if k=="None" else k):[str(v) for v in row] for k,row in table.items()}}


def prepare():
    odd=observe(TRAIN,answers=True,parity=1)[1]
    calibration=records(odd,observe(TRAIN,answers=True)[1])
    write(OUT/"calibration_predictions.json",calibration)
    write(OUT/"calibration.json",decide(calibration))
    fit=observe(TRAIN,answers=True,parity=None)[1]
    predictions={b:records(fit,observe(b,parity=None)[1]) for b in BOOKS}
    write(OUT/"predictions.json",predictions)
    controls={}
    for b,rs in predictions.items():
        controls[b]={key:decide([dict(r,truth=r[key]) for r in rs]) for key in ("local","baseline")}
        if [controls[b][k]["decision"] for k in ("local","baseline")]!=["support","clear_failure"]:
            raise ValueError("Failed planted controls")
    write(OUT/"controls.json",controls)
    for b,pair in controls.items():
        print(b,{k:v["decision"] for k,v in pair.items()})


def joint(books):
    if set(books)!=set(BOOKS):
        raise ValueError("Incomplete book panel")
    decisions={r["decision"] for r in books.values()}
    if decisions=={"support"}:
        return "support"
    if "clear_failure" in decisions:
        return "clear_failure"
    return "unassessable" if "unassessable" in decisions else "inconclusive"


def grade():
    path=OUT/"release.json"
    release=json.loads(path.read_bytes())
    review=(ROOT/release["review_file"]).read_bytes()
    if sha256(review).hexdigest()!=release["review_sha256"] or release["accepted_verdict"]!="PROCEED AS FROZEN":
        raise ValueError("Unverified release")
    pred=json.loads((OUT/"predictions.json").read_bytes())
    if sha256((OUT/"predictions.json").read_bytes()).hexdigest()!=release["predictions_sha256"]:
        raise ValueError("Prediction digest differs")
    for b in BOOKS:
        if sha256((RAW/(b+".json")).read_bytes()).hexdigest()!=release["source_sha256"][b]:
            raise ValueError("Source changed")
    with (OUT/"attempt.json").open("x") as f:
        json.dump(release,f)
    try:
        result={}
        graded={}
        for b in BOOKS:
            targets=observe(b,answers=True,parity=None)[1]
            truth={uid(frame):(leaf,uid(y) if y is not None else None) for frame,(leaf,y) in targets.items()}
            rows=[]
            for r in pred[b]:
                leaf,y=truth[r["id"]]
                if leaf!=r["leaf"]:
                    raise ValueError("Target leaf mismatch")
                rows.append(dict(r,truth=y))
            graded[b]=rows
            result[b]=decide(rows)
        write(OUT/"graded.json",graded)
        write(OUT/"score.json",{"joint":joint(result),"books":result})
        for b,r in result.items():
            print(b,r["decision"],r["missing"],r["rows"]["full"])
    except Exception as exc:
        write(OUT/"stop.json",{"reason":str(exc),"joint":"unassessable"})
        raise


if __name__=="__main__":
    {"prepare":prepare,"grade":grade}[sys.argv[1]]()
