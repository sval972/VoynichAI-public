"""Certify interval overlap for a common multiplier of fixed sharing moments."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1967 as previous

base,page,encode=previous.base,previous.page,previous.encode
SOURCE={"results/E1967/producer.json.gz":"6102491bd277fa287e8d9b2cbdac1e324c9e0a499919e2540c55ae466c2c3f39"}
OUT="results/E1968"
REG="data/metadata/E1968_registration.json"
PROTOCOL="experiments/E1968_COMMON_SHARING_CAPACITY_PROTOCOL.md"
CODE="tools/E1968.py"
VIEWS=previous.VIEWS
METRICS=previous.METRICS[:2]
PART_ERROR=Fraction(1,100_000_000)
MARGIN=Fraction(1)


def read(path,digest):
    raw=(ROOT/path).read_bytes()
    assert sha256(raw).hexdigest()==digest
    assert len(raw)<=4*1024**2
    data=gzip.decompress(raw)
    assert len(data)<=4*1024**2
    return data


def lines_for(d0,slope,error,tight,audit):
    # Exact stored centre and outward or inward bounds on the fitted line.
    assert slope>2*error
    e=-error if tight else error
    lower=d0-e
    upper=d0+e
    bigger_slope=slope+2*e
    smaller_slope=slope-2*e
    if audit:
        constraints=((-bigger_slope,MARGIN-lower),(smaller_slope,MARGIN+upper))
        lo=max((q/p for p,q in constraints if p<0),default=Fraction(0))
        hi=min(q/p for p,q in constraints if p>0)
        return max(Fraction(0),lo),hi
    return max(Fraction(0),(lower-MARGIN)/bigger_slope),(upper+MARGIN)/smaller_slope


def intersection(intervals):
    return max(a for a,b in intervals),min(b for a,b in intervals)


def scale(rows,j):
    denominator=sum(r["pair_opportunities"] for r in rows)
    if not denominator:
        return None
    seen=sum(r["observed"][j] for r in rows)
    for r in rows:
        assert 0<=r["pair_opportunities"]<=10_000_000
        assert r["expected"][0]==r["expected"][1]
        assert r["expected"][2][j]+PART_ERROR>=r["expected"][0][j]
    start=sum(r["expected"][0][j] for r in rows)
    end=sum(r["expected"][2][j] for r in rows)
    weight=Fraction(1000,denominator)
    return (seen-start)*weight,(end-start)*weight,len(rows)*PART_ERROR*weight


def numeric(x):
    x=Fraction(x)
    return dict(exact=str(x),decimal=round(float(x),10))


def serial(pair):
    return [numeric(x) for x in pair]


def feasible(groups,subset,audit):
    records={}
    bands={}
    for m in METRICS:
        vals=[groups[g][m] for g in subset]
        x,s,err=(sum(xs)/len(subset) for xs in zip(*vals,strict=True))
        best=lines_for(x,s,err,False,audit)
        guaranteed=lines_for(x,s,err,True,audit)
        assert best[0]<=guaranteed[0] and guaranteed[1]<=best[1]
        bands[m]=(best,guaranteed)
        records[m]=dict(base_residual=numeric(x),unit_shift=numeric(s),base_error=numeric(err),
                        outward=serial(best),inward=serial(guaranteed))
    outer=intersection([bands[m][0] for m in METRICS])
    inner=intersection([bands[m][1] for m in METRICS]+[(Fraction(0),Fraction(21))])
    gap=outer[0]-outer[1]
    verdict="EXCLUDED" if gap>0 else "FEASIBLE_WITHIN_0_21" if inner[0]<=inner[1] else "OPEN"
    return (dict(groups=len(subset),rates=records,outer=serial(outer),
                 inner_0_21=serial(inner),signed_outer_gap=numeric(gap),decision=verdict),
            outer,inner)


def evaluate(raw,audit,budget,checkpoint,owned):
    data=json.loads(raw,parse_float=Fraction)
    if not owned:
        assert data["outcome"]=="SHARED_WORD_PREFERENCES_OPEN"
    out={}
    panels=[]
    exclusion=[]
    for v in VIEWS:
        refer=data["views"][v]
        assert refer["support"]["passes"]
        groups={}
        for g,b in sorted(refer["ledger"].items()):
            parts=previous.full.all_parts(b)
            t={m:scale(parts,j) for j,m in enumerate(METRICS)}
            if t[METRICS[0]] is None:
                assert all(x is None for x in t.values())
                continue
            groups[g]=t
        active=sorted(groups)
        r,full,_=feasible(groups,active,audit)
        panels.append(full)
        deletes={}
        for g in active:
            d,_,_=feasible(groups,[k for k in active if k!=g],audit)
            deletes[g]=d
            budget()
        passed=r["decision"]=="EXCLUDED" and all(d["decision"]=="EXCLUDED" for d in deletes.values())
        exclusion.append(passed)
        out[v]=dict(full=r,deletions=deletes,excluded_full_and_deletions=passed)
        checkpoint(dict(stage="MULTIPLIER_INTERVALS",view=v,groups=len(active),deletions=len(deletes)))
    joint=intersection(panels)
    outcome="COMMON_SHARING_CAPACITY_"+("BOTH_EXCLUDED" if all(exclusion) else
                                     "FULL_JOINT_EXCLUDED" if joint[0]>joint[1] else "OPEN")
    return dict(views=out,cross_witness_full_outward=serial(joint),outcome=outcome,
                source_policy="E1967_ARCHIVED_AGGREGATE_ONLY")


def qualify():
    a=lines_for(Fraction(5),Fraction(2),Fraction(0),False,False)
    assert a==(Fraction(2),Fraction(3))
    z=lines_for(Fraction(5),Fraction(2),Fraction(1,10),False,True)
    k=lines_for(Fraction(5),Fraction(2),Fraction(1,10),True,False)
    assert z[0]<a[0]<k[0]<k[1]<a[1]<z[1]
    assert k==lines_for(Fraction(5),Fraction(2),Fraction(1,10),True,True)
    assert intersection((a,(Fraction(1),Fraction(3,2))))==(Fraction(2),Fraction(3,2))


def fixture():
    counts=dict(pair_opportunities=1000,observed=[13,6,7],
                expected=[[1,1,0],[1,1,0],[5,4,1]])
    ledger={"test-group-"+str(i):{"page":dict(parts=[counts])} for i in range(30)}
    return dict(views={v:dict(ledger=ledger,support=dict(passes=True)) for v in VIEWS})


def run_once(path,digest,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak,consumed=time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<120
    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                budget()
            base.write(f"{out}/{phase}_source_journal.json",dict(path=path,sha256=digest,
                       role="E1967_ARCHIVED_AGGREGATE_ONLY"))
            consumed.append(path)
            raw=read(path,digest)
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
        p=out+"/invented_aggregate.json.gz"
        with gzip.open(ROOT/p,"xb") as f:
            f.write(encode(fixture()))
        for audit in (False,True):
            receipt=run_once(p,base.sha(p),out,audit,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert result["outcome"]=="COMMON_SHARING_CAPACITY_BOTH_EXCLUDED"
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["exact interval intersections and widening","fixed moment accounting",
                "all group deletions and both invented paths"]))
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
        print("PREFLIGHT_PASS")
        return
    print(json.dumps(run_once(*next(iter(SOURCE.items())),OUT,"--audit" in sys.argv,freeze)))


if __name__=="__main__":
    main()
