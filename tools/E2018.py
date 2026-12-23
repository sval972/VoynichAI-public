"""Evaluate two exact three-spelling bounds on the frozen numeric E2010 frame."""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import gzip
import io
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1986 as parent

base, page, encode, roles = parent.base, parent.page, parent.encode, parent
SOURCE = {"results/E2010/producer.json.gz": "42b7ff0365dd8be7cf56fcb601456a4e3c3fd9bbae56eba732c55fd0bef27d3d"}
REG = "data/metadata/E2018_registration.json"
PROTOCOL = "experiments/E2018_THREE_SPELLING_PROTOCOL.md"
CODE = "tools/E2018.py"
OUT = "results/E2018"
VIEWS = ("ZL_EVA","IT_EVA")
HARD_SECONDS = 120


def read_numeric(path, digest):
    assert path in SOURCE or path.startswith(OUT+"/owned/")
    data=(ROOT/path).read_bytes()
    assert len(data)<4*1024**2 and sha256(data).hexdigest()==digest
    with gzip.GzipFile(fileobj=io.BytesIO(data)) as stream:
        raw=stream.read(4*1024**2+1)
    assert len(raw)<=4*1024**2
    return json.loads(raw)


RIVALS = {"UP_TO_THREE": (2,1), "NO_TRIANGLE": (99,70)}
LABELS = ("TYPED","CANONICAL")
Q = 10**12


def signed(triple, weight, divisor):
    exact, sub, indel = triple
    return divisor*(sub+indel) - weight*exact


def project(row, weight, divisor, audit):
    n = row["cross"]
    observed, independent, common = (row[k] for k in ("observed","independent","common_products"))
    assert len(observed)==len(independent)==len(common)==3
    area=Q*Q
    assert all(type(z) is int and z>=0 for z in (*observed,*independent,*common))
    assert sum(observed)<=n and sum(independent)<=n*area
    assert 0<=row["common_mass"]<=Q and sum(common)<=row["common_mass"]**2
    expected = signed(independent,weight,divisor)
    seen = signed(observed,weight,divisor)*area
    if audit:
        laws = row["roles"]
        assert sum(x["n"] for x in laws)==n
        assert [sum(x["observed"][i] for x in laws) for i in range(3)]==observed
        assert [sum(x["n"]*x["products"][i] for x in laws) for i in range(3)]==independent
        signed_sum = sum(x["n"]*signed(x["products"],weight,divisor) for x in laws)
        assert expected==signed_sum
    cap = n*max(0,-signed(common,weight,divisor))
    return (n, seen-expected, cap)


def ratio(cells, divisor):
    n, lift, cap = map(sum,zip(*cells,strict=True))
    assert n>0 and cap>=0
    norm=F(1000, n*divisor*Q**2)
    return dict(n=n,signed_lift=str(norm*lift),cap=str(norm*cap),
                residual=str(norm*(lift-cap)),probability_floor=str(max(F(0),norm*(lift-cap)/1000)))


def evaluate(data, audit, budget, checkpoint, owned):
    assert data["quanta"]==Q and data["protected_access"] is False
    assert set(data["views"])==set(VIEWS)
    result={}
    page_n,part_n=0,0
    for index, view in enumerate(VIEWS):
        original=data["views"][view]
        groups={}
        for g,pages in original["ledger"].items():
            page_n+=len(pages)
            pool=[z for p in pages.values() for z in p["parts"]]
            part_n+=len(pool)
            cells=[]
            for part in pool:
                n=part["pair_opportunities"]
                if not n:
                    assert part["forms"]=={}
                    continue
                a,b=(part["forms"][label] for label in LABELS)
                assert a["cross"]==b["cross"]==n
                assert a["observed"][0]==b["observed"][0] and a["independent"][0]==b["independent"][0]
                assert a["common_mass"]==b["common_mass"] and a["common_products"][0]==b["common_products"][0]
                cells.append(part["forms"])
            if not cells:
                continue
            n=sum(x["TYPED"]["cross"] for x in cells)
            item=groups[g]=dict(pairs=n,forms={})
            for label in LABELS:
                old=ratio([project(x[label],1,1,audit) for x in cells],1)
                parent=original["numbers"][label][g]
                assert all(F(old[k])==F(parent[j]) for k,j in
                           (("signed_lift","contrast"),("cap","cap"),("residual","residual")))
                item["forms"][label]={key:ratio([project(x[label],weight,scale,audit) for x in cells],scale)
                                     for key,(weight,scale) in RIVALS.items()}
            checkpoint(dict(stage="SIGNED_CAPACITY",view=view,group=g,pairs=n))
            budget()
        n=sum(row["pairs"] for row in groups.values())
        support=dict(n=n,groups=len(groups),passes=n>=5000 and len(groups)>=25)
        if not owned:
            assert (n,len(groups))==((30633,30),(220169,42))[index]
        out=result[view]=dict(groups=groups,support=support,decision="UNASSESSABLE")
        if not support["passes"]:
            continue
        effects={}
        for i,label in enumerate(LABELS):
            by_label=effects[label]={}
            for j,rival in enumerate(RIVALS):
                val={g:F(row["forms"][label][rival]["residual"]) for g,row in groups.items()}
                signed_mean=sum(F(row["forms"][label][rival]["signed_lift"]) for row in groups.values())/len(groups)
                cap_mean=sum(F(row["forms"][label][rival]["cap"]) for row in groups.values())/len(groups)
                s=roles.statistic({g:(x,x) for g,x in val.items()},2018000+100*index+2*i+j,audit,1)
                by_label[rival]=s|dict(signed_mean=float(signed_mean),cap_mean=float(cap_mean))
        verdicts={r:all(effects[label][r]["positive"] for label in LABELS) for r in RIVALS}
        decision=next((r+"_EXCLUDED" for r,x in verdicts.items() if x),"OPEN")
        out.update(effects=effects,excludes=verdicts,decision=decision)
    if not owned:
        assert (page_n,part_n)==(183,252)
    return dict(views=result,geometry=[page_n,part_n],protected_access=False,
                outcome="/".join(result[v]["decision"] for v in VIEWS))


def fixture():
    data={}
    m=Q**2
    for v,exact,near in (("ZL_EVA",140,265),("IT_EVA",125,255)):
        n=1000
        o=[exact,near,0]
        p=[m//10,m//5,0]
        row=dict(cross=n,observed=o,independent=[n*x for x in p],common_products=p,common_mass=Q,
                 roles=[dict(roles=[0,2],n=n,observed=o,products=p)])
        book={f"f{i}":{f"f{i}r":dict(parts=[dict(pair_opportunities=n,forms={k:row for k in LABELS})])}
              for i in range(1,27)}
        old=ratio([project(row,1,1,False)],1)
        one=dict(contrast=old["signed_lift"],cap=old["cap"],residual=old["residual"])
        data[v]=dict(ledger=book,numbers={k:{g:one for g in book} for k in LABELS})
    return dict(views=data,quanta=Q,protected_access=False)


def qualify():
    assert 99*99>2*70*70
    for a in range(31):
        for b in range(31-a):
            c=30-a-b
            e=a*a+b*b+c*c
            triangle=2*(a*b+b*c+c*a)
            path=2*b*(a+c)
            assert triangle<=2*e and 70*path<=99*e
    equal_mass=3*10**2
    triangle_near=6*10**2
    assert triangle_near==2*equal_mass and 70*triangle_near>99*equal_mass
    assert 0 < 99**2-2*70**2 < 2
    primary=project(dict(cross=100,observed=[50,0,0],independent=[20*Q**2,0,0],
                         common_products=[Q**2//5,0,0],common_mass=Q),2,1,False)
    assert primary==(100,-60*Q**2,40*Q**2)


def run_once(path,digest,out,audit,freeze,owned=False):
    phase = "auditor" if audit else "producer"
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        if peak>=256*1024**2 or time.monotonic()-start>=HARD_SECONDS:
            raise RuntimeError("time or memory cap reached")
    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f"{out}/{phase}_source_journal.json",dict(path=path,sha256=digest))
            consumed.append(path)
            result=evaluate(read_numeric(path,digest),audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        path=out+"/invented_numeric.json.gz"
        with gzip.open(ROOT/path,"xb") as stream:
            stream.write(encode(fixture()))
        for audit in (False,True):
            receipt=run_once(path,base.sha(path),out,audit,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        data=base.readgz(out+"/producer.json.gz")
        assert data["outcome"]=="NO_TRIANGLE_EXCLUDED/UP_TO_THREE_EXCLUDED"
        assert all(z["support"]["passes"] for z in data["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["496 exhaustive three-form distributions","both graph criteria and a nonzero cap",
                "preserved one-unit comparison and two complete invented numeric phases"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    audit="--audit" in sys.argv
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys()&reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{path}"],cwd=ROOT)).hexdigest()==base.sha(path)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS")
        return
    print(json.dumps(run_once(*next(iter(SOURCE.items())),OUT,audit,freeze)))


if __name__=="__main__":
    main()
