"""Exercise the complete offer path with profiles from the seven monitored invented books."""
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys

from tools.phase1_b3_custody import FAMILIES, arms, issue, schedule, score, store
from tools.phase1_b3_grades import grade,paired
from tools.phase1_b3_offers import read_one, train
from tools.phase1_b3_practice import DEST
from tools.phase1_b3_replay import replay
from tools.monitored_study_pass import run
from tools.phase1_b3_run import profile,digest
from tools.phase1_b3_faults import main as thresholds
from src.statistics.campaign_calibration import FULL


def read(p):
    return json.loads(p.read_bytes())


def fixtures(profile):
    # Use a complete invented measurement with controlled perturbations.
    a=deepcopy(profile)
    a["predictive_support"]["25"]["groups"]=20
    a["lines"],a["groups"],a["openings"]=2600,70,180
    for u in [a["statistics"],*a["omissions"]]:
        for i in range(1,28):
            u.setdefault(str(i),None)
            if u[str(i)] is None:u[str(i)]=0
    b=deepcopy(a)
    for u in [b["statistics"],*b["omissions"]]:u["16"]+=2
    banks={"left":{"x":[a,a]},"right":{"y":[b,b]}}
    cal={"left":[a],"right":[b]}
    model=train(banks,cal,"IT",FULL)
    def call(q=a,bank=banks,m=model):return read_one(q,bank,m,"IT","full")
    assert call()["accepted"]==["left"]
    assert call(m={**model,"bands":{}})["status"]=="unassessable"
    tied={"left":{"x":[a,a]},"right":{"y":[a,a]}}
    assert call(bank=tied,m=train(tied,{"left":[a],"right":[a]},"IT",FULL))["status"]=="tie"
    dup={**banks,"left":{"x":[a,a],"z":[a,a]}}
    assert call(bank=dup,m=train(dup,cal,"IT",FULL))["status"]=="unassessable"
    broken=deepcopy(a);broken["omissions"].pop()
    assert call(q=broken)["status"]=="unassessable"
    broken=deepcopy(a);broken["omissions"][3]["16"]=None
    assert call(q=broken)["status"]=="unassessable"
    far=deepcopy(b)
    for u in [far["statistics"],*far["omissions"]]:u["16"]+=3
    assert call(q=far)["status"]=="refusal"
    decoded=[]
    for salt,bs in [(b"first",banks),(b"second",dict(reversed(banks.items())))]:
        c,j=issue(a,bs,model,"IT","full",salt,"anonymous")
        decoded.append(sorted(j["candidates"][u] for u in c["accepted"]))
        committed=deepcopy(c)
        j["truth"]="different hidden grade"
        assert issue(a,bs,model,"IT","full",salt,"anonymous")[0]==committed
    assert decoded==[["left"]]*2
    return ["unique","absent band","admitted tie","setting tie","missing omission","undefined omission",
            "supported refusal","permuted handles and presentation","changed concealed truth"]


def integration():
    plan=read(Path("results/preparation/phase1/whole_work/plan.json"))
    rows=[r for r in schedule(plan) if r["index"]<(2 if r["stage"]=="reference" else 1)]
    rows=[r for r in rows if r["stage"]!="challenge" or r["work"]=="Dante"]
    profiles={}; resources={}
    for f in (*FAMILIES,"delete"):
        prefix=DEST/(f+"_241395")
        raw=prefix.with_suffix(".json").read_bytes()
        p=json.loads(raw)
        for r in rows:
            if r["family"]==f:profiles[r["sig"]]=p
        resources[f]={"profile_sha256":sha256(raw).hexdigest(),"book":p["book"],
                      "monitor":read(prefix.with_suffix(".resources.json")),"java":p["details"].get("java")}
    folder=DEST/"sealed_synthetic_final"
    pin=score(rows,profiles,folder,practice=True)
    store(folder/"commitment.json",pin)
    result=grade(folder)
    audit=replay(folder,result,expected_slots=[0],paired=paired(result))
    corrupt=deepcopy(result)
    next(iter(corrupt.values()))["false_absent"]+=1
    try:replay(folder,corrupt,expected_slots=[0])
    except AssertionError:pass
    else:raise AssertionError("altered aggregate escaped replay")
    for family in FAMILIES:
        for work in ("Dante","Manzoni"):
            lost=[]
            for i in range(10):
                a=arms(family,i,work)
                assert len(a["true_absent"])==len(a["wrong_absent"])==5
                lost.extend(set(a["full"])-set(a["wrong_absent"]))
            assert len(set(lost[:5]))==len(set(lost[5:]))==5
    scratch=DEST/"interrupt_fixture";scratch.mkdir(exist_ok=False)
    name="interrupted"
    try:run(scratch,name,lambda:(_ for _ in ()).throw(ValueError("injected after marker")))
    except ValueError:pass
    assert (scratch/(name+".fault.json")).exists() and profile(scratch,name) is None
    try:run(scratch,name,lambda:{"unlicensed_retry":True})
    except RuntimeError:pass
    else:raise AssertionError("interrupted book retried")
    run(scratch,"good",lambda:{"invented":True})
    assert profile(scratch,"good") is None
    store(scratch/"good.seal.json",dict(sig="good",data=digest(scratch/"good.json"),
          monitor=digest(scratch/"good.resources.json")))
    assert profile(scratch,"good")=={"invented":True}
    return dict(pin=pin,audit=audit,resources=resources,fixtures=fixtures(p["profiles"]["IT"]["joint"]),
                ten_slot_fixtures=thresholds(),interruption="fault retained, second start refused, incomplete seal unavailable",
                status_counts=dict(Counter(v["status"] for v in read(folder/"calls.json").values())))


if __name__=="__main__":
    run(DEST,"integration_final",integration,cpu_cap=180)
