"""Separate physical-group coverage from the paired held width contrast."""

from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1987 as numeric
from tools import E1986 as role

base,page,encode=role.base,role.page,role.encode
read_once=numeric.read_once
VIEWS=("ZL_EVA","IT_EVA")
OUT="results/E2001"
REG="data/metadata/E2001_registration.json"
PROTOCOL="experiments/E2001_MATCHED_WIDTH_CONTRAST_GROUPS_PROTOCOL.md"
CODE="tools/E2001.py"
SOURCE={"results/E2000/producer.json.gz":
        "c559d013169ded5245f762a6d47842f084046c4e2006281b33420d016fd3f6ba"}
DIM=13
UPPER=tuple((i,j) for i in range(DIM) for j in range(i,DIM))
EXPECTED=((30,30633),(42,220169))


def project(row,direction,Q,audit):
    assert len(direction)==DIM and sum(direction)==0 and any(direction)
    n=row["cross"]
    if audit:
        matrix=[[0]*DIM for _ in range(DIM)]
        for (i,j),v in zip(UPPER,row["matrix"],strict=True):
            matrix[i][j]=matrix[j][i]=v
        assert all(sum(z)==0 for z in matrix)
        weighted=sum(sum(z*w for z,w in zip(line,direction,strict=True))*u
                     for line,u in zip(matrix,direction,strict=True))
    else:
        weighted=sum(v*direction[i]*direction[j]*(1+(i!=j))
                     for v,(i,j) in zip(row["matrix"],UPPER,strict=True))
    return F(weighted*1000,2*n*Q*Q*sum(u*u for u in direction))


def mean(rows,keys):
    assert keys
    return sum(rows[k] for k in keys)/len(keys)


def components(z,i,excluded=None):
    a=set(z)-{excluded}
    b=set(i)-{excluded}
    s=a&b
    zfull,ifull=mean(z,a),mean(i,b)
    zcommon,icommon=mean(z,s),mean(i,s)
    full=zfull-ifull
    inside=zcommon-icommon
    outside=(zfull-zcommon,icommon-ifull)
    assert full==inside+sum(outside)
    return dict(full=full,inside=inside,coverage=sum(outside),zl_roster=outside[0],
                it_roster=outside[1],zl_full=zfull,it_full=ifull,zl_shared=zcommon,it_shared=icommon)


def format_values(values):
    return {k:str(v) for k,v in values.items()}


def evaluate(raw,audit,budget,checkpoint,owned):
    assert raw["outcome"] in ("OPEN","COMMON_EXCLUDED")
    assert not raw["protected_access"] and raw["quanta"]==10**12
    assert all(f["qualified"] for f in raw["fits"].values())
    profiles,groups={},{}
    for j,v in enumerate(VIEWS):
        a=raw["views"][v]
        active={g:t for g,t in a["held"].items() if t["cross"]}
        if not owned:
            assert (len(active),sum(x["cross"] for x in active.values()))==EXPECTED[j]
        profiles[v],groups[v]={},{}
        for g,row in sorted(active.items()):
            f=row["fold"]
            assert row["excluded"]==[f]
            score=project(row,raw["fits"][str(f)]["direction"],raw["quanta"],audit)
            assert score==F(a["projection"][g])
            profiles[v][g]=score
            groups[v][g]=dict(fold=f,pairs=row["cross"],value=str(score))
            checkpoint(dict(view=v,group=g,stage="MATCHED_WIDTH_CONTRAST",pairs=row["cross"]))
            budget()
        if not owned:
            assert abs(float(mean(profiles[v],active))-a["effects"]["mean"])<1e-12
    z,i=[profiles[v] for v in VIEWS]
    s=sorted(set(z)&set(i))
    support=dict(groups=len(s),pairs={v:sum(groups[v][g]["pairs"] for g in s) for v in VIEWS})
    support["passes"]=len(s)>=25 and min(support["pairs"].values())>=5000
    result=dict(support=support,group_values=groups,common=s,
        exclusive={v:sorted(set(x)-set(s)) for v,x in zip(VIEWS,(z,i),strict=True)},protected_access=False)
    if not support["passes"]:
        return result|dict(outcome="UNASSESSABLE")
    sig=components(z,i)
    deletion={g:components(z,i,g) for g in sorted(set(z)|set(i))}
    bounds={k:[str(min(z[k] for z in deletion.values())),str(max(z[k] for z in deletion.values()))] for k in sig}
    effects=role.statistic({g:[z[g]-i[g]]*2 for g in s},2001000,audit,F(1,5))
    zl=role.statistic({g:[z[g]]*2 for g in s},2001001,audit,F(1,5))
    it=role.statistic({g:[i[g]]*2 for g in s},2001002,audit,F(1,5))
    direction=next((code for key,code in (("negative","ZL_LOWER"),("positive","IT_LOWER"),
         ("equivalent","PAIRED_EQUIVALENT")) if effects[key]),"OPEN")
    return result|dict(outcome=direction,decomposition=format_values(sig),
        deletions={g:format_values(q) for g,q in deletion.items()},deletion_ranges=bounds,
        paired=effects,matched_witnesses=dict(zip(VIEWS,(zl,it),strict=True)))


def fixture(separation=False):
    Q=10**12
    n=1000
    direction=[1,-1]+[0]*(DIM-2)
    out=dict(outcome="OPEN",protected_access=False,quanta=Q,
             fits={"0":dict(qualified=True,direction=direction)},views={})
    for v in VIEWS:
        scores={f"owned-g{i}":((-10 if v=="ZL_EVA" else 0) if separation else 0) for i in range(25)}
        scores[v]=25 if v=="ZL_EVA" else -25
        rows={}
        for g,value in scores.items():
            m=n*Q**2*value//1000
            matrix=[m*direction[i]*direction[j] for i,j in UPPER]
            rows[g]=dict(matrix=matrix,cross=n,fold=0,excluded=[0])
        out["views"][v]=dict(held=rows,projection={g:str(x) for g,x in scores.items()})
    return out


def qualify():
    for expected,difference in (("PAIRED_EQUIVALENT",False),("ZL_LOWER",True)):
        raw=fixture(difference)
        a=evaluate(raw,False,lambda:None,lambda _:None,True)
        b=evaluate(raw,True,lambda:None,lambda _:None,True)
        assert a==b and a["outcome"]==expected
        known=a["decomposition"]
        assert F(known["inside"])==(-10 if difference else 0)
        assert F(known["full"])==F(known["inside"])+F(known["coverage"])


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
        assert result["outcome"]=="ZL_LOWER" and result["support"]["passes"]
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["known roster-only and paired effects", "expanded and triangular exact projections",
                "exact decomposition and two complete invented phases"]))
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
