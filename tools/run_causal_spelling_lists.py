"""Full causal TRAIN spelling-generator forecast, simulation and independent audit."""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1588 as source
from tools.profile_cell_runner import install_guard, resolved
from tools.run_indel_partners import parent
from src.statistics import causal_generator_study as study
from tools.productive_profile_runner import compare

SOURCE="results/E008/v1/converted_loci.jsonl.gz"
SHA="b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8"
META=["data/metadata/folio_split.json","data/metadata/E005_development_folds.json"]
SPEC="data/metadata/E2258_registration.json"
OWN="results/preparation/20261123_causal_spelling_lists/rehearsal"


def encode(x):
    return json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


def write(path,obj):
    with path.open("xb") as f:f.write(encode(obj))


def evaluate(raw,split,folds,audit,budget,checkpoint,owned,emit):
    entries,policies=source.parse_records(raw,split,folds,audit,budget,owned)
    assert policies==source.POLICY_COUNTS
    results={};identities={}
    for v,items in entries.items():
        rows=[];identities[v]=[]
        for locus,r in items.items():
            words=tuple(r["tokens"][1:])
            rows.append(dict(words=words,group=r["group"],page=r["page"],fold=r["fold"],locus=locus,start=r["role"]["source_line_start"]))
        rows.sort(key=lambda r:(r["page"],r["start"],r["locus"]))
        for row in rows:
            r=items[row["locus"]]
            identities[v].append([row["locus"],r["role"],r["unit_span_digest"],hashlib.sha256(encode(row["words"])).hexdigest()])
        assert (len(rows),sum(len(r["words"])+1 for r in rows),len({r["group"] for r in rows}))==source.EXPECTED[v]
        results[v]=study.evaluate_view(rows,v,audit,cohorts=19,checkpoint=checkpoint,emit=emit)
    return dict(role="INVENTED_CAUSAL_GENERATION" if owned else "DERIVED_TRAIN_CAUSAL_GENERATION",
                outcome=study.decision(results),identities=identities,views=results,policy_counts=policies)


def run(phase,spec_path,freeze,owned=False):
    start=time.monotonic()
    if owned:
        assert spec_path==OWN+"/spec.json" and freeze=="invented"
    else:
        assert spec_path==SPEC and subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
    spec_bytes=resolved(spec_path).read_bytes()
    if not owned:assert subprocess.check_output(["git","show",freeze+":"+spec_path])==spec_bytes
    spec=json.loads(spec_bytes)
    if owned:
        assert spec["source"]==OWN+"/source.jsonl.gz" and spec["out"]==OWN+"/output" and spec["sha256"]!=SHA
        assert spec["metadata"]==[OWN+"/split.json",OWN+"/folds.json"]
    else:
        assert (spec["source"],spec["sha256"],spec["metadata"],spec["out"])==(SOURCE,SHA,META,"results/E2258")
    out=resolved(spec["out"]);out.mkdir(parents=True,exist_ok=True)
    admitted=set();hashing=set();install_guard(spec_path,out,admitted,hashing)
    assert set(spec["bindings"]).isdisjoint([spec["source"],*spec["metadata"]])
    for p,h in spec["bindings"].items():
        path=resolved(p);hashing.add(path)
        try:assert hashlib.sha256(path.read_bytes()).hexdigest()==h,p
        finally:hashing.remove(path)
    assert not list(out.glob("*failure.json"))
    prior=None
    if phase=="auditor":
        prior=json.loads((out/"producer_receipt.json").read_bytes())
        assert prior["status"]=="PASS" and prior["freeze"]==freeze
    write(out/(phase+"_started.json"),dict(phase=phase,freeze=freeze))
    exposed=[];peak=0
    try:
        with (out/(phase+"_admissions.jsonl")).open("xb") as journal,(out/(phase+"_progress.jsonl")).open("xb") as progress:
            def budget():
                if time.monotonic()-start>2700:raise TimeoutError("2700 second phase limit")
            def checkpoint(*row):
                nonlocal peak
                peak=max(peak,parent.local.previous.working_set())
                assert peak<768*1024**2
                budget();progress.write(encode(row)+b"\n");progress.flush()
            def read(p,h,role):
                assert p not in exposed
                exposed.append(p);journal.write(encode(dict(path=p,sha256=h,role=role))+b"\n");journal.flush()
                path=resolved(p);admitted.add(path)
                try:data=path.read_bytes()
                finally:admitted.remove(path)
                assert hashlib.sha256(data).hexdigest()==h
                return data
            split,ff=[json.loads(read(p,h,"LAYOUT")) for p,h in zip(spec["metadata"],spec["meta_hashes"],strict=True)]
            raw=gzip.decompress(read(spec["source"],spec["sha256"],"OWNED" if owned else "E008_DERIVED_TRAIN"))
            assert len(raw)<64*1024**2
            simpath=out/(phase+"_generated.jsonl.gz")
            simhash=hashlib.sha256();ncohorts=0
            with simpath.open("xb") as file,gzip.GzipFile(fileobj=file,mode="wb",mtime=0,compresslevel=4) as sim:
                def emit(view,group,model,cohort,seq,counts,digest):
                    nonlocal ncohorts
                    row=encode(dict(view=view,group=group,model=model,cohort=cohort,records=seq))+b"\n"
                    simhash.update(row);sim.write(row);ncohorts+=1
                    checkpoint(view,group,model,cohort,counts,digest)
                    assert file.tell()<64*1024**2
                data=evaluate(raw,split,ff["folds"],phase=="auditor",budget,checkpoint,owned,emit)
            assert ncohorts==88*3*19
            if owned:assert data["outcome"].startswith("LEX_")
            payload=gzip.compress(encode(data),mtime=0)
            assert len(payload)<64*1024**2
            with (out/(phase+"_output.json.gz")).open("xb") as f:f.write(payload)
            digest=hashlib.sha256(payload).hexdigest();delta=None
            if prior:
                ref=(out/"producer_output.json.gz").read_bytes()
                assert hashlib.sha256(ref).hexdigest()==prior["sha256"]
                delta=compare(json.loads(gzip.decompress(ref)),json.loads(gzip.decompress(payload)))
                assert prior["decoded_simulation_sha256"]==simhash.hexdigest()
            checkpoint("both","complete")
            receipt=dict(status="PASS",sha256=digest,freeze=freeze,owned=owned,exposed=exposed,
                         outcome=data["outcome"],decoded_simulation_sha256=simhash.hexdigest(),group_cohorts=ncohorts,maximum_audit_delta=delta,seconds=time.monotonic()-start,peak_bytes=peak)
            write(out/(phase+"_receipt.json"),receipt);print(json.dumps(receipt),flush=True)
    except BaseException as exc:
        write(out/(phase+"_original_failure.json"),dict(error=repr(exc),exposed=exposed))
        raise


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("phase",choices=("producer","auditor"));ap.add_argument("--spec",required=True)
    ap.add_argument("--freeze",required=True);ap.add_argument("--owned",action="store_true")
    args=ap.parse_args();run(args.phase,args.spec,args.freeze,args.owned)
