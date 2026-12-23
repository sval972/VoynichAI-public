"""Bound shared emissions whose individual state contains at most two spellings."""

from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1987 as numeric
from tools import E1986 as roles

base,page,encode,ref = roles.base,roles.page,roles.encode,roles.ref
read_once = numeric.read_once
VIEWS,QUANTA = roles.VIEWS,ref.Q
OUT = "results/E1997"
REG = "data/metadata/E1997_registration.json"
PROTOCOL = "experiments/E1997_TWO_VARIANT_SEED_CAPACITY_PROTOCOL.md"
CODE = "tools/E1997.py"
SOURCE = {"results/E1991/producer.json.gz":
          "ecf5bc45c272ce8d7c5236dc71f6a43fe83ca4cbb072c4f7812b58558293c059"}
EXPECTED = {"ZL_EVA":(30633,30),"IT_EVA":(220169,42)}


def numerator(term, Q):
    n = term["cross"]
    observed = term["cross_hits"]
    model = term["cross_baseline"]
    o = (observed[1]+observed[2]-observed[0])*Q**2
    d = model[1]+model[2]-model[0]
    a,b,c,_ = term["coefficients"][0]
    assert 0<=a[0]<=a[1]<=Q and -Q<=b[0]<=b[1]<=0 and -Q<=c[0]<=c[1]<=0
    assert all(hi-lo<=1 for lo,hi in (a,b,c))
    m = term["common_mass"]
    assert 0<=m<=Q and sum(observed)<=n
    lower = max(0,Q-a[1]+b[0]+c[0])
    upper = max(0,Q-a[0]+b[1]+c[1])
    assert 0<=lower<=upper<=Q
    return n,o,d,n*m*m*lower,n*m*m*upper


def group_terms(pages,Q,audit):
    parts = [p for page in pages.values() for p in page.get("parts",()) if p["cross"]]
    if not parts:
        return None
    if audit:
        g = [numerator(p,Q) for p in parts]
        n,o,e,lo,hi = map(sum,zip(*g,strict=True))
        contrast = sum((F(t[1]-t[2],Q**2) for t in g),F(0))*F(1000,n)
        bounds = [sum((F(t[i],Q**3) for t in g),F(0))*F(1000,n) for i in (3,4)]
    else:
        n=o=e=lo=hi=0
        for p in parts:
            nn,oo,ee,ll,hh = numerator(p,Q)
            n+=nn
            o+=oo
            e+=ee
            lo+=ll
            hi+=hh
        contrast = F(1000*(o-e),n*Q**2)
        bounds = [F(1000*k,n*Q**3) for k in (lo,hi)]
    assert 0 <= bounds[0] <= bounds[1] <= 1000
    return dict(opportunities=n,parts=len(parts),contrast=str(contrast),optimistic_cap=list(map(str,bounds)),
                excess=[str(contrast-bounds[1]),str(contrast-bounds[0])],
                observed_numerator=o,independent_numerator=e,cap_numerators=[lo,hi])


def describe(ledger,seed,audit):
    n=len(ledger)
    total=sum(row["opportunities"] for row in ledger.values())
    support=dict(groups=n,opportunities=total,passes=n>=25 and total>=5000)
    if not support["passes"]:
        return dict(support=support)
    # Keep the upper cap fixed when constructing the inference over a conservative excess.
    lower={g:[F(row["excess"][0])]*2 for g,row in ledger.items()}
    effect=roles.statistic(lower,seed,audit,1)
    mean=sum(v[0] for v in lower.values())/n
    tau=max(F(0),mean/2000)
    deletion=max(F(0),min((mean*n-v[0])/(n-1) for v in lower.values())/2000)
    return dict(support=support,rate=effect,decision="EXCLUDED" if effect["positive"] else "OPEN",
                mean_contrast=str(sum(F(row["contrast"]) for row in ledger.values())/n),
                mean_upper_cap=str(sum(F(row["optimistic_cap"][1]) for row in ledger.values())/n),
                necessary_weighted_outside_two=str(tau),
                minimum_deletion_outside_two=str(deletion))


def evaluate(raw,audit,budget,checkpoint,owned):
    assert raw["outcome"]=="ASSESSED" and not raw["protected_access"] and raw["quanta"]==QUANTA
    views={}
    pages=parts=0
    for i,v in enumerate(VIEWS):
        book=raw["views"][v]["ledger"]
        pages+=sum(len(a) for a in book.values())
        parts+=sum(len(row.get("parts",())) for b in book.values() for row in b.values())
        ledger={}
        for g,b in sorted(book.items()):
            out=group_terms(b,QUANTA,audit)
            if out is not None:
                ledger[g]=out
            budget()
            checkpoint(dict(view=v,group=g,stage="TWO_VARIANT_CAPACITY",pages=len(b),eligible=out is not None))
        d=describe(ledger,1997000+100*i,audit)
        if not owned:
            assert tuple(d["support"][key] for key in ("opportunities","groups"))==EXPECTED[v]
        views[v]=d|dict(ledger=ledger)
    if not owned:
        assert (pages,parts)==(183,252)
    if not all(v["support"]["passes"] for v in views.values()):
        outcome="UNASSESSABLE"
    elif all(v["decision"]=="EXCLUDED" for v in views.values()):
        outcome="BOTH_EXCLUDED"
    elif any(v["decision"]=="EXCLUDED" for v in views.values()):
        outcome="ONE_EXCLUDED"
    else:
        outcome="OPEN"
    return dict(outcome=outcome,views=views,pages=pages,parts=parts,quanta=QUANTA,protected_access=False)


def difference(prob):
    q = range(6)
    near = sum(prob[i]*prob[j] for i,j in product(q,repeat=2) if i!=j and i//3==j//3)
    exact = sum(x*x for x in prob)
    return near-exact


def fixture(positive):
    n=6000
    r = []
    coefficients = [list(ref.outward_unit(t)) for t in (F(5,6),F(-1,3),F(0),F(1,2))]
    for _ in range(2):
        r.append(dict(cross=n,cross_hits=([1250,2500,0] if positive else [1500,2250,0]),
                        cross_baseline=[n*QUANTA**2//6,n*QUANTA**2//3,0],
                        common_mass=QUANTA,coefficients=[coefficients]))
    b = {f"owned-{i}":{"one":dict(parts=r)} for i in range(30)}
    return dict(outcome="ASSESSED",protected_access=False,quanta=QUANTA,
                views={v:dict(ledger=b) for v in VIEWS})


def qualify():
    q = [F(1,6)]*6
    triple_states=[[F(1,3) if i//3==j else F(0) for i in range(6)] for j in (0,1)]
    double_states=[[F(1,2) if i in edge else F(0) for i in range(6)] for edge in
                   [x for x in combinations(range(6),2) if x[0]//3==x[1]//3]]
    for box,lift in ((triple_states,F(1,6)),(double_states,F(-1,6))):
        assert [sum(row[i] for row in box)/len(box) for i in range(6)]==q
        assert sum(difference(p) for p in box)/len(box)-difference(q)==lift
        for p in box:
            tau=1-sum(sorted(p)[-2:])
            assert difference(p)<=2*tau-tau**2
        shifts=[[r+(p[i]-r)/2 for i,r in enumerate(q)] for p in box]
        assert all(sum(x)==1 and min(x)>=0 for x in shifts)
        assert sum(difference(p) for p in shifts)/len(shifts)-difference(q)==lift/4
    assert difference(q)==F(1,6)
    zero=fixture(False)
    a=evaluate(zero,False,lambda:None,lambda _:None,True)
    b=evaluate(zero,True,lambda:None,lambda _:None,True)
    assert a==b and a["outcome"]=="OPEN"
    assert all(F(v["mean_upper_cap"])==0 for v in a["views"].values())
    yes=fixture(True)
    a=evaluate(yes,False,lambda:None,lambda _:None,True)
    b=evaluate(yes,True,lambda:None,lambda _:None,True)
    assert a==b and a["outcome"]=="BOTH_EXCLUDED"
    assert all(F(v["necessary_weighted_outside_two"])==F(1,48) for v in a["views"].values())

    term=next(iter(yes["views"].values()))["ledger"]["owned-0"]["one"]["parts"][0]
    term=term|dict(coefficients=[[[QUANTA//2,QUANTA//2+1],[-1,0],[0,0],[0,0]]],common_mass=QUANTA//2)
    vals=numerator(term,QUANTA)
    assert vals[3]<vals[4] and F(vals[4],term["cross"]*QUANTA**3)==F(1,8)


def run_once(path,digest,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak,consumed=time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        assert peak<256*1024**2 and time.monotonic()-start<90
    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
                budget()
            base.write(f"{out}/{phase}_source_journal.json",dict(path=path,sha256=digest,
                       role="CURATED_TRAIN_NUMERIC"))
            consumed.append(path)
            raw=read_once(path,digest)
            result=evaluate(raw,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",
            dict(freeze=freeze,error_type=type(error).__name__,error=str(error),consumed=consumed,
                 remaining_passes_retired=True,elapsed=time.monotonic()-start))
        raise


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        p=out+"/invented_numeric.json.gz"
        with gzip.open(ROOT/p,"xb") as f:
            f.write(encode(fixture(True)))
        for audit in (False,True):
            receipt=run_once(p,base.sha(p),out,audit,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert result["outcome"]=="BOTH_EXCLUDED"
        assert all(x["support"]["passes"] for x in result["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["one, two and three variant exact laws", "weighted mass outside the largest two",
                "signed cap arithmetic and independent group reconstruction", "both complete known-answer phases"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys()&reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS", json.dumps(dict(phase_started=False)))
        return
    print(json.dumps(run_once(*next(iter(SOURCE.items())),OUT,"--audit" in sys.argv,freeze)))


if __name__=="__main__":
    main()
