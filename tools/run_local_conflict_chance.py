"""Guarded new TRAIN word-allocation comparison; matched inventories for local conflict opportunity."""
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
from src.statistics import local_conflict_chance as study

SOURCE="results/E008/v1/converted_loci.jsonl.gz"
SHA="b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8"
META=["data/metadata/folio_split.json","data/metadata/E005_development_folds.json"]
SPEC="data/metadata/E2257_registration.json"
OWN="results/preparation/20261123_local_conflict_chance/rehearsal"


def encode(x):
    return json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


def write(path,obj):
    with path.open("xb") as f:f.write(encode(obj))


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policies=source.parse_records(raw,split,folds,audit,budget,owned)
    assert policies==source.POLICY_COUNTS
    left,right=[entries[v] for v in source.VIEWS]
    common=sorted(left.keys() & right.keys())
    assert len(common)==679 and all(left[k]["group"]==right[k]["group"] and left[k]["page"]==right[k]["page"] for k in common)
    views={};identities={};counts={}
    for j,(view,rows) in enumerate(entries.items()):
        assert (len(rows),sum(len(r["tokens"]) for r in rows.values()),len({r["group"] for r in rows.values()}))==source.EXPECTED[view]
        panel=[];ids=[];pairs=0
        for locus in common:
            r=rows[locus];words=tuple(r["tokens"][1:])
            panel.append(dict(words=words,page=r["page"],group=r["group"],locus=locus))
            ids.append([locus,r["role"],r["unit_span_digest"],hashlib.sha256(encode(words)).hexdigest()])
            book=study.allocation.geometry([(r["page"],words)],audit)[1]
            pairs+=sum(book.values())
        assert len({r["group"] for r in panel})==43 and sum(len(r["words"]) for r in panel)==(4968,5023)[j]
        if not owned:assert pairs==(371,390)[j]
        views[view]=panel;identities[view]=ids;counts[view]=pairs
    result=study.evaluate(views,audit,checkpoint)
    for view,models in result.items():
        for mode,info in models.items():
            assert info["cases"]["FULL"]["observed"][1]==0
            if owned:assert info["status"]=="UNUSUAL_ABSENCE" and info["compatible_triple_excess"]
    statuses=[models["ENDS"]["status"] for models in result.values()]
    outcome=statuses[0] if len(set(statuses))==1 else "MIXED"
    return dict(role="OWNED_LOCAL_PATHS" if owned else "DERIVED_TRAIN_LOCAL_PATHS",outcome=outcome,
                policy_counts=policies,counts=counts,views=result,identities=identities)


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
        assert (spec["source"],spec["sha256"],spec["metadata"],spec["out"])==(SOURCE,SHA,META,"results/E2257")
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
                if time.monotonic()-start>600:raise TimeoutError("600 second phase limit")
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
            data=evaluate(raw,split,ff["folds"],phase=="auditor",budget,checkpoint,owned)
            payload=gzip.compress(encode(data),mtime=0)
            assert len(payload)<32*1024**2
            with (out/(phase+"_output.json.gz")).open("xb") as f:f.write(payload)
            digest=hashlib.sha256(payload).hexdigest()
            if prior:assert prior["sha256"]==digest
            checkpoint("both","complete")
            receipt=dict(status="PASS",sha256=digest,freeze=freeze,owned=owned,exposed=exposed,
                         outcome=data["outcome"],seconds=time.monotonic()-start,peak_bytes=peak)
            write(out/(phase+"_receipt.json"),receipt);print(json.dumps(receipt),flush=True)
    except BaseException as exc:
        write(out/(phase+"_original_failure.json"),dict(error=repr(exc),exposed=exposed))
        raise


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("phase",choices=("producer","auditor"));ap.add_argument("--spec",required=True)
    ap.add_argument("--freeze",required=True);ap.add_argument("--owned",action="store_true")
    args=ap.parse_args();run(args.phase,args.spec,args.freeze,args.owned)
