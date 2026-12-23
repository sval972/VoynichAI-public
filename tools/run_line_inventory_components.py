"""Rearrange original page inventories analytically in observed and simulated text."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import argparse,gzip,json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.statistics import group_law_archive as archive, line_inventory_components as study
from tools import run_group_law_mixture as parent
from tools.profile_cell_runner import install_guard,resolved
from tools.productive_profile_runner import compare

SPEC="data/metadata/E2260_registration.json"
OWN="results/preparation/20261123_line_inventory"
MIXED="results/E2259/producer_output.json.gz"
MIXED_SHA="4c0de0785287a9f51f83990989e733ab3584f81504557ff0a05386b80599587f"


def check(records,reference,pages,audit):
    stats=study.group(records,pages,audit)
    assert stats["observed"]==reference[:2] and stats["den"]==reference[2]
    return stats


def project(spec,read,record,audit,owned):
    split,fold_table=[json.loads(read(k,h,"LAYOUT")) for k,h in zip(spec["meta"],spec["meta_hashes"],strict=True)]
    pdata,edata=[json.loads(gzip.decompress(read(k,h,"DERIVED_COMPOSITE"))) for k,h in zip(spec["parents"][:2],spec["hashes"][:2],strict=True)]
    groups=archive.reconcile(pdata,edata,split,fold_table["folds"],owned)
    previous=json.loads(gzip.decompress(read(spec["count_source"],spec["count_hash"],"E2259_COUNTS")))
    sim=read(spec["parents"][2],spec["hashes"][2],"SYNTHETIC_COLLECTION",True)
    seen=set();stream=defaultdict(dict)
    for line in sim.splitlines():
        t=json.loads(line);v,g,m,j=[t[k] for k in ("view","group","model","cohort")]
        key=v,g,m,j
        assert key not in seen and (v,g) in groups and m in ("LEX","EDIT","RETURN") and 0<=j<19
        seen.add(key)
        if m=="EDIT":stream[v,g][j]=t["records"]
    assert len(seen)==5016
    del sim
    result={}
    for v in archive.VIEWS:
        book={}
        for view,g in sorted(groups):
            if v!=view:continue
            rows,_=groups[v,g];pages=[r["page"] for r in rows]
            original=[r["text"].split(" ") for r in rows]
            old=previous["views"][v]["book"][g];den=old["observed"]["den"][1]
            ref=old["observed"]["num"]
            entry={"actual":check(original,[ref[2],ref[3],den],pages,audit),"PAGE":[],"EDIT":[]}
            record(v,g,"observed",entry["actual"])
            widths=[[len(w) for w in seq] for seq in original]
            for j,a in enumerate(pdata["views"][v]["book"][g]["generation"]["PAGE"]):
                key=f"{v}/{g}/PAGE/{j}";path=spec["page_prefix"]+key+".json.gz"
                assert a["output"]=={"key":key,"sha256":spec["pages"][path]}
                texts=json.loads(gzip.decompress(read(path,spec["pages"][path],"SYNTHETIC_PAGE")))
                assert sha256(archive.encode(texts)+b"\n").hexdigest()==a["sha256"]
                seqs=[s.split(" ") for s in texts];other=stream[v,g][j]
                assert sha256(archive.encode(other)).hexdigest()==edata["views"][v]["ledger"][g]["generated_sha256"]["EDIT"][j]
                for m,seq in (("PAGE",seqs),("EDIT",other)):
                    assert [[len(w) for w in line] for line in seq]==widths
                    num=old["draws"][m][j]
                    entry[m].append(check(seq,[num[2],num[3],den],pages,audit))
                record(v,g,j,entry["PAGE"][-1],entry["EDIT"][-1])
            assert len(entry["PAGE"])==len(entry["EDIT"])==19
            book[g]=entry
        result[v]=dict(book=book,assessment=study.assess(book))
        record(v,"complete")
    return dict(views=result,outcome=study.verdict(result),
                secondary={m+"/"+k:study.verdict(result,m,k) for m in study.BUDGETS for k in study.KINDS})


def run(phase,spec_path,freeze,owned):
    start=time.monotonic();audit=phase=="auditor"
    assert spec_path==(OWN+"/spec.json" if owned else SPEC)
    sb=resolved(spec_path).read_bytes();s=json.loads(sb)
    if owned:
        assert freeze=="invented" and s["out"]==OWN+"/output" and s["count_source"]==parent.OWN+"/output/producer_output.json.gz"
        assert all(p.startswith(parent.OWN+"/") for p in s["parents"]+s["meta"])
        assert s["page_prefix"]==parent.OWN+"/generation/" and not set(s["hashes"])&set(parent.H)
    else:
        assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        assert subprocess.check_output(["git","show",freeze+":"+spec_path])==sb
        assert (s["parents"],s["hashes"],s["meta"],s["page_prefix"],s["count_source"],s["count_hash"],s["out"])==(parent.PARENT,parent.H,parent.META,parent.PAGEDIR,MIXED,MIXED_SHA,"results/E2260")
    out=resolved(s["out"]);out.mkdir(parents=True,exist_ok=True)
    admitted=set();hashing=set();install_guard(spec_path,out,admitted,hashing)
    for p,h in s["bindings"].items():
        x=resolved(p);hashing.add(x)
        try:assert sha256(x.read_bytes()).hexdigest()==h,p
        finally:hashing.remove(x)
    assert not list(out.glob("*failure.json"))
    prior=json.loads((out/"producer_receipt.json").read_bytes()) if audit else None
    if prior:assert prior["freeze"]==freeze and prior["status"]=="PASS"
    parent.dump(out/(phase+"_started.json"),dict(freeze=freeze,phase=phase))
    seen=set();peak=0
    try:
        with (out/(phase+"_admissions.jsonl")).open("xb") as journal,(out/(phase+"_progress.jsonl")).open("xb") as log:
            def read(p,h,role,decode=False):
                assert p not in seen
                seen.add(p);journal.write(archive.encode([p,h,role])+b"\n");journal.flush()
                x=resolved(p);admitted.add(x)
                try:data=x.read_bytes()
                finally:admitted.remove(x)
                if decode:data=gzip.decompress(data)
                assert sha256(data).hexdigest()==h and len(data)<64*1024**2,p
                return data
            def record(*row):
                nonlocal peak
                peak=max(peak,parent.resource.parent.local.previous.working_set())
                assert peak<768*1024**2 and time.monotonic()-start<900
                log.write(archive.encode(row)+b"\n");log.flush()
            data=project(s,read,record,audit,owned)
            assert len(seen)==1678
            payload=gzip.compress(archive.encode(data),mtime=0);assert len(payload)<64*1024**2
            with (out/(phase+"_output.json.gz")).open("xb") as f:f.write(payload)
            delta=None
            if prior:
                original=(out/"producer_output.json.gz").read_bytes()
                assert sha256(original).hexdigest()==prior["sha256"]
                delta=compare(json.loads(gzip.decompress(original)),json.loads(gzip.decompress(payload)))
            record("complete")
            receipt=dict(freeze=freeze,status="PASS",outcome=data["outcome"],sha256=sha256(payload).hexdigest(),
                         maximum_difference=delta,exposures=len(seen),seconds=time.monotonic()-start,peak_bytes=peak)
            parent.dump(out/(phase+"_receipt.json"),receipt);print(receipt,flush=True)
    except BaseException as exc:
        parent.dump(out/(phase+"_original_failure.json"),dict(error=repr(exc),admissions=len(seen)))
        raise


if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("phase",choices=("producer","auditor"));ap.add_argument("--spec",required=True)
    ap.add_argument("--freeze",required=True);ap.add_argument("--owned",action="store_true");a=ap.parse_args()
    run(a.phase,a.spec,a.freeze,a.owned)
