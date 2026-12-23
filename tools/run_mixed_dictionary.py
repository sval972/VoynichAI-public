"""Guarded TRAIN certificate for all intact-record reading choices."""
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
from src.statistics import mixed_dictionary as study
from tools import run_local_dictionaries as local
from tools.profile_cell_runner import install_guard,resolved

PREP="results/preparation/20261123_mixed_dictionary"
SOURCE="results/E2248/producer_output.json.gz"
SHA="7e29110abfb59cab1aa332950553923b1eb16fd2ff95cafd23b4d455581ad6a2"
SPLIT="data/metadata/folio_split.json"
CONTROLS={"incompatible":"MIXED_READING_NINETY_EXCLUDED","rescued":"MIXED_READING_NINETY_CONSTRUCTIBLE"}


def run(phase,spec_path,freeze):
    started=time.monotonic()
    raw=resolved(spec_path).read_bytes()
    assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
    assert subprocess.check_output(["git","show",freeze+":"+spec_path])==raw
    spec=json.loads(raw)
    if spec["owned"]:
        label=spec["scenario"]
        assert label in CONTROLS
        base=PREP+"/"+label
        assert (spec["source"],spec["split"],spec["out"])==(base+"/invented.json.gz",base+"/split.json",base+"/qualification")
        assert spec["sha256"]!=SHA
    else:
        assert (spec["source"],spec["sha256"],spec["out"],spec["split"])==(SOURCE,SHA,"results/E2249",SPLIT)
    assert spec["source"] not in spec["bindings"] and spec["split"] in spec["bindings"]
    out=resolved(spec["out"])
    allowed,hashing=set(),set()
    install_guard(spec_path,out,allowed,hashing)
    for name,h in spec["bindings"].items():
        f=resolved(name)
        hashing.add(f)
        assert hashlib.sha256(f.read_bytes()).hexdigest()==h,name
        hashing.remove(f)
    assert not list(out.glob("*failure.json"))
    parent=None
    if phase!="producer":
        prior="producer" if phase=="auditor" else "auditor"
        parent=json.loads((out/(prior+"_receipt.json")).read_bytes())
        assert parent["freeze"]==freeze and parent["status"]=="PASS"
    local.previous.save(out/(phase+"_started.json"),dict(freeze=freeze,phase=phase))
    exposures=[]
    peak=0
    try:
        with (out/(phase+"_admissions.jsonl")).open("x",encoding="utf8") as journal, (
                out/(phase+"_progress.jsonl")).open("x",encoding="utf8") as progress:
            def read(path,role):
                assert path not in exposures
                exposures.append(path)
                journal.write(json.dumps(dict(path=path,role=role))+"\n")
                journal.flush()
                f=resolved(path)
                allowed.add(f)
                try:return f.read_bytes()
                finally:allowed.remove(f)

            def checkpoint(group):
                nonlocal peak
                peak=max(peak,local.previous.working_set())
                assert peak<512*1024**2 and time.monotonic()-started<300
                progress.write(json.dumps(dict(omitted=group,elapsed=time.monotonic()-started))+"\n")
                progress.flush()

            if phase=="verify":
                raw=(out/"producer_output.json.gz").read_bytes()
                assert hashlib.sha256(raw).hexdigest()==parent["sha256"]
                packet=json.loads(gzip.decompress(raw))
                assert packet["role"]=="DERIVED_TRAIN_MIXED_DICTIONARIES"
                split=packet["scoped_split"]
            else:
                split=json.loads(read(spec["split"],"SPLIT"))
                raw=read(spec["source"],"INVENTED" if spec["owned"] else "NEW_E2248_TRAIN_RECORD_EDGES")
                assert hashlib.sha256(raw).hexdigest()==spec["sha256"]
                packet=json.loads(gzip.decompress(raw))
                assert packet["role"]=="DERIVED_TRAIN_LOCAL_DICTIONARY"
            records=packet["records"]
            provenance=packet["provenance"]
            groups,rows=study.unpack(records,split,provenance)
            totals=[sum(sum(r[j].values()) for r in rows) for j in (1,2)]
            if not spec["owned"]:assert totals==[371,390]
            result=study.evaluate(groups,rows,phase!="producer",checkpoint)
            if spec["owned"]:
                assert result["outcome"]==CONTROLS[label]
                for c in result["cases"].values():
                    assert all(10*c["tables"][v]["training_loss"]>c["tables"][v]["training_weight"] for v in study.local.VIEWS)
            candidate=dict(role="DERIVED_TRAIN_MIXED_DICTIONARIES",records=records,
                           provenance=provenance,scoped_split={g:split[g] for g in groups},result=result)
            payload=gzip.compress(json.dumps(candidate,sort_keys=True,separators=(",",":")).encode(),mtime=0,compresslevel=4)
            digest=hashlib.sha256(payload).hexdigest()
            if phase!="verify":
                with (out/(phase+"_output.json.gz")).open("xb") as f:f.write(payload)
            if parent:assert parent["sha256"]==digest
            checkpoint("COMPLETE")
            assert sum(f.stat().st_size for f in out.iterdir() if f.is_file())<64*1024**2
            receipt=dict(status="PASS",freeze=freeze,sha256=digest,outcome=result["outcome"],
                         original_reads=int(phase!="verify"),split_decodes=int(phase!="verify"),
                         new_copy_reads=int(phase=="verify"),protected_reads=0,
                         seconds=time.monotonic()-started,peak_sampled_bytes=peak)
            local.previous.save(out/(phase+"_receipt.json"),receipt)
            print(json.dumps(receipt),flush=True)
    except BaseException as error:
        local.previous.save(out/(phase+"_original_failure.json"),dict(error=repr(error),exposures=exposures))
        raise


if __name__=="__main__":
    args=argparse.ArgumentParser()
    args.add_argument("phase",choices=("producer","auditor","verify"))
    args.add_argument("--spec",required=True)
    args.add_argument("--freeze",required=True)
    a=args.parse_args()
    run(a.phase,a.spec,a.freeze)
