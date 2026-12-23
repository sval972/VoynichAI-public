"""Bound centrally symmetric vocabulary shifts from two numeric TRAIN archives."""

from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import gzip
from io import BytesIO
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1986 as roles

base,page,encode=roles.base,roles.page,roles.encode
VIEWS,EVENTS=roles.VIEWS,roles.EVENTS
OUT="results/E1987"
REG="data/metadata/E1987_registration.json"
PROTOCOL="experiments/E1987_SYMMETRIC_STATE_CAPACITY_PROTOCOL.md"
CODE="tools/E1987.py"
SOURCE={
 "results/E1985/producer.json.gz":"062b154b3ad4a8f17e9d68be5cc64255160e445a748807e5a142403132897701",
 "results/E1986/producer.json.gz":"cd402384eb31d71137b95dc319bfaed7cbc870ccc74a108b9f4ad1b790652fc7",
}
ANCHORS={
 "ZL_EVA":(1971440,28,.00602956895949248,30633,30,10.929345292576011),
 "IT_EVA":(39207472,38,.006152379669559452,220169,42,5.894285580163695),
}


def pages(book):
    return (p for leaf in book.values() for p in leaf.get("parts",()))


def common_group(book,Q,audit):
    ledger=[]
    for p in pages(book):
        n=p["triples"]
        if not n:
            continue
        pair=F(p["projected_pair"],3*Q**2)
        mass=F(p["anchor_mass"],Q)
        observed=pair/n
        lo,hi=[F(x,Q) for x in p["anchor_coefficients"][0]]
        assert 0<=lo<=hi<=1 and 0<=mass<=1
        cap=[mass**2*(1-a) for a in (hi,lo)]
        ledger.append((n,observed,cap))
    d=sum(p[0] for p in ledger)
    if not d:
        return None
    obs=sum(n*v for n,v,_ in ledger)*1000/d
    bound=[sum(n*c[j] for n,_,c in ledger)*1000/d for j in (0,1)]
    if audit:
        shift=[sum(n*(v-c[j]) for n,v,c in ledger)*1000/d for j in (1,0)]
    else:
        shift=[obs-e for e in reversed(bound)]
    assert shift==[obs-e for e in reversed(bound)]
    return dict(n=d,observed=obs,ceiling=bound,excess=shift)


def broad_group(book,Q,audit):
    cells=[c for p in pages(book) for c in p["cells"] if c["roles"][0]!=c["roles"][1]]
    d=sum(c["pairs"] for c in cells)
    if not d:
        return None
    scale=F(1000,d)
    obs=[]
    independent=[]
    excess=[]
    for j in range(3):
        lhs=sum(c["observed"][j] for c in cells)*scale
        expected=[F(sum(c["independent"][j][i] for c in cells),Q)*scale for i in (0,1)]
        if audit:
            gap=[sum(F(c["observed"][j])-2*F(c["independent"][j][i],Q) for c in cells)*scale
                 for i in (1,0)]
        else:
            gap=[lhs-2*q for q in reversed(expected)]
        assert gap==[lhs-2*q for q in reversed(expected)]
        obs.append(lhs)
        independent.append(expected)
        excess.append(gap)
    return dict(n=d,observed=obs+[sum(obs)],
                independent=independent+[[sum(x[j] for x in independent) for j in (0,1)]],
                excess=excess+[[sum(x[j] for x in excess) for j in (0,1)]])


def summarize(v,view,area,audit,owned,measure,seed):
    build,floor=(common_group,2000) if measure=="COMMON" else (broad_group,5000)
    stats={g:result for g,book in view["ledger"].items() if (result:=build(book,area,audit)) is not None}
    count=sum(r["n"] for r in stats.values())
    n=len(stats)
    support=dict(opportunities=count,groups=n,passes=count>=floor and n>=25)
    result=dict(support=support)
    if not owned:
        a,b,c,d,e,f=ANCHORS[v]
        if measure=="COMMON":
            assert (count,n)==(a,b)
            assert abs(float(sum(x["observed"] for x in stats.values())/n/1000)-c)<1e-12
            assert view["support"]["triples"]==count
        else:
            assert (count,n)==(d,e)
            check=sum(x["observed"][0]-sum(x["independent"][0])/2 for x in stats.values())/n
            assert abs(float(check)-f)<1e-9
            assert view["support"]["cross"]["opportunities"]==count
    if not support["passes"]:
        return result
    if measure=="COMMON":
        dec=roles.statistic({g:x["excess"] for g,x in stats.items()},seed,audit,1)
        return result|dict(statistics=dec,observed=float(sum(x["observed"] for x in stats.values())/n),
            ceiling=[float(sum(x["ceiling"][i] for x in stats.values())/n) for i in (0,1)])
    comparisons={}
    for j,name in enumerate(EVENTS):
        dec=roles.statistic({g:x["excess"][j] for g,x in stats.items()},seed+1+j,audit,3 if j==3 else 1)
        d=dict(observed=float(sum(x["observed"][j] for x in stats.values())/n),
                ceiling=[float(2*sum(x["independent"][j][i] for x in stats.values())/n) for i in (0,1)])
        comparisons[name]=dec|d
    return result|dict(statistics=comparisons)


def evaluate(center,role,audit,budget,checkpoint,owned):
    assert not center["protected_access"] and not role["protected_access"]
    assert center["quanta"]==10**12 and role["quanta"]==10**24
    if not owned:
        assert center["outcome"]=="EQUIVALENT" and role["outcome"]=="CROSS_POSITIVE_ROLE_DIFFERENCE_OPEN"
        assert center["anchor"]["status"]=="EXCLUDED"
    tables={}
    for i,v in enumerate(VIEWS):
        seed=1987000+100*i
        tables[v]=dict(common=summarize(v,center["views"][v],center["quanta"],audit,owned,"COMMON",seed),
                       broad=summarize(v,role["views"][v],role["quanta"],audit,owned,"BROAD",seed))
        budget()
        checkpoint(dict(view=v,stage="SYMMETRIC_CEILINGS"))
    dispositions={}
    for k in ("common","broad"):
        data=[x[k] for x in tables.values()]
        if not all(x["support"]["passes"] for x in data):
            dispositions[k]="UNASSESSABLE"
            continue
        chosen=[x["statistics"] if k=="common" else x["statistics"]["EXACT"] for x in data]
        dispositions[k]="EXCLUDED" if all(x["positive"] for x in chosen) else "OPEN"
    return dict(outcome="COMMON_"+dispositions["common"]+"_ROLE_SPECIFIC_"+dispositions["broad"],
                dispositions=dispositions,views=tables,protected_access=False)


def fixture(effect=True):
    Q=10**12
    row1=dict(triples=1000,projected_pair=(18 if effect else 0)*Q**2,
              anchor_mass=Q//10,anchor_coefficients=[[9*Q//10,9*Q//10],[0,Q]])
    row2=dict(cells=[dict(roles=[1,2],pairs=1000,
        observed=[15 if effect else 5,12,19],
        independent=[[5*Q**2,5*Q**2],[6*Q**2,6*Q**2],[8*Q**2,8*Q**2]])])
    return [dict(protected_access=False,quanta=q,views={
            v:dict(ledger={str(g):{"invented":dict(parts=[row])} for g in range(27)})
            for v in VIEWS}) for q,row in ((Q,row1),(Q**2,row2))]


def qualify():
    q=(F(3,8),F(1,4),F(3,8))
    p=(F(1,4),F(1,2),F(1,4))
    shift=(F(1,8),F(-1,8),F(0))
    laws=[[(a+s*d,b+s*d) for a,b,d in zip(q,p,shift,strict=True)] for s in (-1,1)]
    iid=sum(a*b for a,b in zip(q,p,strict=True))
    linked=sum(sum(a*b for a,b in pairs) for pairs in laws)/2
    assert linked-iid==sum(x*x for x in shift) and linked<=2*iid
    assert linked-iid<=sum(min(a,b)**2 for a,b in zip(q,p,strict=True))
    for planted in (False,True):
        a,b=fixture(planted)
        got=[evaluate(a,b,test,lambda:None,lambda _:None,True) for test in (False,True)]
        assert got[0]==got[1]
        ex="EXCLUDED" if planted else "OPEN"
        assert got[0]["dispositions"]==dict(common=ex,broad=ex)


def read_once(path,digest):
    raw=(ROOT/path).read_bytes()
    assert len(raw)<8*1024**2 and sha256(raw).hexdigest()==digest
    with gzip.GzipFile(fileobj=BytesIO(raw)) as stream:
        decoded=stream.read(16*1024**2+1)
    assert len(decoded)<=16*1024**2
    return json.loads(decoded)


def run_once(sources,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak,consumed=time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        assert peak<384*1024**2 and time.monotonic()-start<120
    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress, (
             ROOT/out/f"{phase}_source_journal.jsonl").open("xb") as journal:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            items=[]
            for path,digest in sources.items():
                journal.write(encode(dict(path=path,sha256=digest,role="CURATED_TRAIN_NUMERIC")))
                journal.flush()
                consumed.append(path)
                items.append(read_once(path,digest))
                budget()
            result=evaluate(*items,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(native_payload_reads=0))
    try:
        qualify()
        files={}
        for i,a in enumerate(fixture()):
            p=out+f"/invented_{i}.json.gz"
            with gzip.open(ROOT/p,"xb") as stream:
                stream.write(encode(a))
            files[p]=base.sha(p)
        for audit in (False,True):
            receipt=run_once(files,out,audit,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        assert base.readgz(out+"/producer.json.gz")["outcome"]=="COMMON_EXCLUDED_ROLE_SPECIFIC_EXCLUDED"
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,error=str(error),
                   native_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",native_payload_reads=0,complete=receipt,
        checks=["finite symmetric law bounds","numeric exact enclosure","known excluded and open cases",
                "independent source journals","complete invented phases"]))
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
        print("PREFLIGHT_PASS",json.dumps(dict(phase_started=False)))
        return
    print(json.dumps(run_once(SOURCE,OUT,"--audit" in sys.argv,freeze)))


if __name__=="__main__":
    main()
