"""Check unique surface replacement sites against exact historical marker extent."""
from collections import Counter, defaultdict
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
from tools import E2027 as prior, E2031 as replacement

hist,history,base,page,encode=prior.hist,prior.history,prior.base,prior.page,prior.encode
roles=replacement.roles
SOURCE=prior.SOURCE
OUT="results/E2039"
REG="data/metadata/E2039_registration.json"
PROTOCOL="experiments/E2039_HISTORICAL_REPLACEMENT_EXTENT_PROTOCOL.md"
CODE="tools/E2039.py"
HARD_SECONDS=100
COVERED={"EXACT_MARKER","BROADER_MARKER","MULTIPLE_MARKERS","SURFACE_ONLY"}
NONINSERT=COVERED|{"NO_REPLACEMENT"}


def indices(a,b,audit,min_length=2):
    n=len(a)
    if len(b)!=n+1 or n<min_length:
        return []
    if audit:
        return [i for i in range(n) if a[:i]==b[:i] and a[i+1:]==b[i+2:]]
    prefix=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),n)
    suffix=next((i for i,(x,y) in enumerate(zip(reversed(a),reversed(b))) if x!=y),n)
    return list(range(max(0,n-1-suffix),min(n,prefix+1)))


def location(row,audit):
    a,b=row["facs"],row["dipl"]
    short,long=len(a),len(b)
    spans=row["spans"]
    altered=[i for i,x in enumerate(spans) if x["facs"]["text"]!=x["dipl"]["text"]]
    assert altered
    n=len(altered)
    if long!=short+1:
        return ["WIDTH_DIFFERS",short,long,n,None,None]
    if prior.deletions(a,b,audit):
        return ["INSERTION_COMPATIBLE",short,long,n,None,None]
    found=indices(a,b,audit)
    # Two feasible sites i<j would make deletion at longer index i+1
    # reproduce the full shorter string from j's prefix and i's suffix.
    assert len(found)<=1
    if not found:
        return ["NO_REPLACEMENT",short,long,n,None,None]
    site=found[0]
    assert a[site] not in (b[site],b[site+1])
    if n!=1:
        return ["MULTIPLE_MARKERS",short,long,n,site,None]
    i=altered[0]
    front=sum(len(x) for x in row["outside_chunks"][:i+1])
    start=front+sum(len(s["facs"]["text"]) for s in spans[:i])
    assert start==front+sum(len(s["dipl"]["text"]) for s in spans[:i])
    x,y=(spans[i][k]["text"] for k in ("facs","dipl"))
    assert a[start:start+len(x)]==x and b[start:start+len(y)]==y
    assert len(y)==len(x)+1
    local=indices(x,y,audit,1)
    bounds=[start,len(x),len(y)]
    if not local:
        return ["SURFACE_ONLY",short,long,n,site,bounds]
    assert [start+i for i in local]==[site]
    status="EXACT_MARKER" if (len(x),len(y))==(1,2) else "BROADER_MARKER"
    return [status,short,long,n,site,bounds]


def summarize(records):
    counts=Counter()
    for status,n,_,_,site,_ in records.values():
        counts["changed"]+=1
        counts[status]+=1
        if status in NONINSERT:
            counts["noninsert_1longer"]+=1
        if status in COVERED:
            counts["surface_G"]+=1
            band="edge" if site in (0,n-1) else "interior"
            counts[f"{band}_surface"]+=1
            counts[f"{band}_exact"]+=int(status=="EXACT_MARKER")
    return dict(counts)


def assessment(ledger,audit):
    results={}
    for k,den,cut,seed in (("COVERAGE","noninsert_1longer",Fraction(1,2),2039000),
                           ("EXACT_EXTENT","surface_G",Fraction(19,20),2039001)):
        dist={p:(x.get("EXACT_MARKER",0),x[den]) for p,x in ledger.items() if x.get(den,0)}
        q=dict(pairs=sum(n for _,n in dist.values()),exact=sum(a for a,_ in dist.values()),pages=len(dist))
        q["passes"]=q["pairs"]>=100 and q["pages"]>=25
        r=results[k]=dict(support=q,status="UNASSESSABLE",threshold=str(cut))
        if q["passes"]:
            values={p:[Fraction(a,n)-cut]*2 for p,(a,n) in dist.items()}
            delta=roles.statistic(values,seed,audit,0)
            label="ABOVE" if delta["positive"] else "BELOW" if delta["negative"] else "OPEN"
            r.update(status=label,centered=delta)
    both={g:(a,b,Fraction(row.get("edge_exact",0),a)-Fraction(row.get("interior_exact",0),b))
          for g,row in ledger.items()
          if (a:=row.get("edge_surface",0)) and (b:=row.get("interior_surface",0))}
    scope=dict(pairs=sum(min(a,b) for a,b,_ in both.values()),pages=len(both))
    scope["passes"]=scope["pairs"]>=100 and scope["pages"]>=25
    out=results["EDGE_MINUS_INTERIOR"]=dict(support=scope,status="UNASSESSABLE")
    if scope["passes"]:
        effect=roles.statistic({p:[d,d] for p,(_,_,d) in both.items()},2039002,audit,Fraction(1,20))
        out.update(effect=effect,status=replacement.decision(effect))
    return results


def evaluate(raw,audit,budget,checkpoint,owned):
    grouped=defaultdict(dict)
    source=defaultdict(Counter)
    fingerprints=defaultdict(sha256)
    seen=set()
    last=-1
    for i,line in enumerate(raw.splitlines()):
        if i%2048==0:
            checkpoint(dict(stage="VERIFY_SOURCE_RECORDS",records=i))
        r=json.loads(line)
        key,start,p=r["record_id"],r["byte_start"],r["page_event_path"] or ""
        assert key not in seen and start>last
        seen.add(key)
        last=start
        fingerprints[p].update(line+b"\n")
        status=r["status"]
        source[p][status]+=1
        if status=="excluded":
            assert r["reason"]
            continue
        assert status=="accepted" and p and r["line_event_path"]
        lengths=hist.aligned_widths(r,audit)
        kind=r["class"]
        source[p][kind]+=1
        if kind=="marked_changed":
            measured=location(r,audit)
            assert measured[1:3]==list(lengths)
            grouped[p][sha256(encode([key,start])).hexdigest()]=measured
        budget()
    census=dict(sum(source.values(),Counter()))
    identity={p:dict(counts=dict(c),sha=fingerprints[p].hexdigest()) for p,c in source.items()}
    book={}
    for p,rows in sorted(grouped.items()):
        book[p]=summarize(rows)
        assert book[p]["changed"]==identity[p]["counts"]["marked_changed"]
        checkpoint(dict(stage="MEASURED_PAGE",page=p,changed=len(rows)))
    total=dict(sum((Counter(row) for row in book.values()),Counter()))
    if not owned:
        assert census==hist.EXPECTED
        assert sum(c["accepted"]>0 for c in source.values())==123
        assert tuple(total[k] for k in ("changed","WIDTH_DIFFERS","INSERTION_COMPATIBLE","noninsert_1longer"))==(
                    21275,8929,1,12345)
    tests=assessment(book,audit)
    result="/".join(x["status"] for x in tests.values())
    return dict(outcome=result,assessments=tests,records=grouped,ledger=book,totals=total,identity=identity,
                source_counts=census,protected_access=False)


def fixture():
    cases = [
        (["","y"],[("a","bc")]),
        (["a",""],[("x","bc")]),
        (["q","y"],[("a","bc")]),
        (["",""],[("qay","qcby")]),
        (["",""],[("abcd","aqqzd")]),
        (["","y"],[("a","ab")]),
        (["","",""],[("a","b"),("x","cx")]),
    ]
    pattern=(0,1,0,1,0,2,2,2,2,3,4,5,6,3)
    for page_index in range(30):
        for ordinal,k in enumerate(pattern):
            chunks,spans=cases[k]
            yield prior.example(f"owned-page-{page_index:02}",f"owned-line-{ordinal//4}",
                                len(pattern)*page_index+ordinal,chunks,spans)


def qualify():
    from itertools import product

    binary=[tuple(x) for n in range(2,6) for x in product("ab",repeat=n)]
    for a in binary:
        for b in binary:
            if len(b)!=len(a)+1:
                continue
            u=indices(a,b,False)
            assert u==indices(a,b,True)
            if len(u)>1:
                assert u[0]+1 in prior.deletions(a,b,True)
            if u and not prior.deletions(a,b,False):
                assert len(u)==1 and a[u[0]] not in b[u[0]:u[0]+2]
    candidates=list(fixture())[:14]
    for audit in (False,True):
        a=[location(r,audit)[0] for r in candidates]
        assert a==["EXACT_MARKER"]*9+["BROADER_MARKER","NO_REPLACEMENT","INSERTION_COMPATIBLE","MULTIPLE_MARKERS","BROADER_MARKER"]
        data=evaluate(b"".join(map(encode,candidates)),audit,lambda:None,lambda _:None,True)
        assert data["outcome"]=="UNASSESSABLE/UNASSESSABLE/UNASSESSABLE"


def verify_producer_receipt(out, freeze, expected_path):
    receipt = base.load(f"{out}/producer_complete.json")
    assert receipt["freeze_commit"] == freeze and receipt["status"] == "COMPLETE"
    assert receipt["sources_consumed"] == [expected_path]
    assert not (ROOT / out / "producer_original_failure.json").exists()


def run_once(path, digest, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f"{out}/{phase}_started.json", dict(freeze=freeze, owned=owned))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        if peak>=768*1024**2 or time.monotonic()-start>=HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")
    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
                budget()
            base.write(f"{out}/{phase}_source_journal.json",dict(
                path=path,sha256=digest,role="DERIVED_E013_PAIRED_ONLY"))
            consumed.append(path)
            raw=history.historical.historical.read(path,digest)
            result=evaluate(raw,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(
            freeze=freeze,error_type=type(error).__name__,error=str(error),consumed=consumed,
            remaining_passes_retired=True,elapsed=time.monotonic()-start,peak_working_set_bytes=peak))
        raise


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(historical_payload_reads=0))
    try:
        qualify()
        p=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as stream:
            for row in fixture():
                stream.write(encode(row))
        digest=base.sha(p)
        run_once(p,digest,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,p)
        receipt=run_once(p,digest,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        data=base.readgz(out+"/producer.json.gz")
        assert data["outcome"]=="ABOVE/BELOW/POSITIVE"
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),historical_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,
        complete=receipt,checks=["unique site, exact and broad marked spans, independent ambiguity and rejection",
                                "whole source reconstruction and two independent full invented passes",
                                "real producer completion receipt"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(
        ["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS")
        return
    audit="--audit" in sys.argv
    phase="auditor" if audit else "producer"
    assert not (ROOT/OUT/f"{phase}_started.json").exists()
    path,digest=next(iter(SOURCE.items()))
    if audit:
        verify_producer_receipt(OUT,freeze,path)
    result=run_once(path,digest,OUT,audit,freeze)
    print(json.dumps(result))


if __name__=="__main__":
    main()
