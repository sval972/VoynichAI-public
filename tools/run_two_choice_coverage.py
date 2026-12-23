"""Robust two-choice training coverage and independent path-charge bounds."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import two_choice_coverage as study
from tools import run_mixed_dictionary as previous
from tools.profile_cell_runner import resolved, install_guard

SOURCE="results/E2249/producer_output.json.gz"
SHA="e1cff35d5cf73a9361e5d0681715ca8ece80a8c259bd916a76d2385ac37ed82b"
SPLIT="data/metadata/folio_split.json"
SPEC="data/metadata/E2255_registration.json"
PREP="results/preparation/20261123_two_choice_coverage/corrected"


def save(path,value):
    with path.open("xb") as f:f.write(json.dumps(value,sort_keys=True,separators=(",",":")).encode())


def run(phase,spec_path,freeze):
    native=spec_path==SPEC
    if native:assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
    else:assert spec_path in [PREP+"/"+t+"/spec.json" for t in ("rescue","reject")] and freeze=="invented"
    body=resolved(spec_path).read_bytes();spec=json.loads(body)
    if native:
        assert body==subprocess.check_output(["git","show",freeze+":"+spec_path])
        assert (spec["source"],spec["sha256"],spec["split"],spec["out"])==(SOURCE,SHA,SPLIT,"results/E2255")
    else:
        base=spec_path.rsplit("/",1)[0]
        assert spec["source"]==base+"/source.json.gz" and spec["sha256"]!=SHA
        assert spec["split"]==base+"/split.json" and spec["out"]==base+"/output"
    out=resolved(spec["out"]);out.mkdir(exist_ok=True,parents=True)
    admitted=set();hashing=set();install_guard(spec_path,out,admitted,hashing)
    assert set(spec["bindings"]).isdisjoint([spec["source"],spec["split"]])
    for p,h in spec["bindings"].items():
        f=resolved(p);hashing.add(f)
        try:assert hashlib.sha256(f.read_bytes()).hexdigest()==h,p
        finally:hashing.remove(f)
    assert not list(out.glob("*failure.json"))
    prior=None
    if phase=="auditor":
        prior=json.loads((out/"producer_receipt.json").read_bytes());assert prior["freeze"]==freeze and prior["status"]=="PASS"
    start=time.monotonic();peak=0;exposures=[]
    save(out/(phase+"_started.json"),dict(freeze=freeze,owned=not native))
    try:
        with (out/(phase+"_admissions.jsonl")).open("x",encoding="utf8") as journal,(out/(phase+"_progress.jsonl")).open("x",encoding="utf8") as progress:
            def read(p,h,role):
                assert p not in exposures
                exposures.append(p);journal.write(json.dumps(dict(path=p,sha256=h,role=role))+"\n");journal.flush()
                path=resolved(p);admitted.add(path)
                try:raw=path.read_bytes()
                finally:admitted.remove(path)
                assert hashlib.sha256(raw).hexdigest()==h
                return raw
            def checkpoint(*info):
                nonlocal peak
                peak=max(peak,previous.local.previous.working_set())
                assert peak<512*1024**2 and time.monotonic()-start<300
                progress.write(json.dumps(info)+"\n");progress.flush()
            split=json.loads(read(spec["split"],spec["split_sha256"],"LAYOUT"))
            raw=read(spec["source"],spec["sha256"],"DERIVED_E2249_TRAIN" if native else "INVENTED")
            packet=json.loads(gzip.decompress(raw))
            assert packet["role"]=="DERIVED_TRAIN_MIXED_DICTIONARIES"
            records=packet["records"];groups,paired=previous.study.unpack(records,split,packet["provenance"])
            assert packet["scoped_split"]=={g:split[g] for g in groups}
            assert [sum(sum(r[j].values()) for r in paired) for j in (1,2)]==[371,390]
            result=study.fit(paired,phase=="auditor",checkpoint)
            if not native:
                assert result["status"]==spec["expected"] and result["cases"]["FULL"]["mandatory_loss"]>0
            data=dict(role="TRAIN_TWO_CHOICE_COVERAGE" if native else "OWNED_TWO_CHOICE",
                      record_keys=[[r["group"],r["key"]] for r in records],
                      projection_sha256=packet["provenance"]["edge_tables_sha256"],result=result)
            payload=gzip.compress(json.dumps(data,sort_keys=True,separators=(",",":")).encode(),mtime=0)
            assert len(payload)<32*1024**2
            digest=hashlib.sha256(payload).hexdigest()
            with (out/(phase+"_output.json.gz")).open("xb") as f:f.write(payload)
            if prior:assert prior["sha256"]==digest
            checkpoint("COMPLETE")
            receipt=dict(freeze=freeze,status="PASS",owned=not native,exposures=exposures,sha256=digest,
                         seconds=time.monotonic()-start,peak_bytes=peak,outcome=result["status"])
            save(out/(phase+"_receipt.json"),receipt);print(json.dumps(receipt),flush=True)
    except BaseException as exc:
        save(out/(phase+"_original_failure.json"),dict(error=repr(exc),exposures=exposures))
        raise


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=("producer","auditor"));p.add_argument("--spec",required=True);p.add_argument("--freeze",required=True)
    a=p.parse_args();run(a.phase,a.spec,a.freeze)
