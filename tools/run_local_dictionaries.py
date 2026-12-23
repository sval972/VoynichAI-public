"""Registered exact locality comparison on one derived TRAIN input per native actor."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import local_dictionaries as science
from src.statistics.dictionary_transport import signature
from tools import run_relative_context as previous
from tools.profile_cell_runner import install_guard, resolved

PREP = "results/preparation/20261123_local_dictionaries"
SOURCE = "results/E2246/producer_output.json.gz"
SHA = "d1baa9ef0982120f96fa27ca70c03646392dc723ce2b9344125cc932a3a5645f"
SCENARIOS = {"coherent":"PHYSICAL_GROUPS_MORE_CONSISTENT",
             "clustered":"PHYSICAL_CONFLICT_CONCENTRATION","neutral":"UNRESOLVED_LOCALITY"}


def run(phase, spec_path, freeze):
    started = time.monotonic()
    raw_spec = resolved(spec_path).read_bytes()
    assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
    assert subprocess.check_output(["git","show",freeze+":"+spec_path])==raw_spec
    spec = json.loads(raw_spec)
    if spec["owned"]:
        name = spec["scenario"]
        assert name in SCENARIOS
        base = PREP+"/"+name
        assert spec["out"]==base+"/qualification" and spec["source"]==base+"/invented.json.gz"
        assert spec["sha256"]!=SHA and spec["metadata"]==[base+"/split.json",base+"/folds.json"]
    else:
        assert (spec["out"],spec["source"],spec["sha256"],spec["metadata"])==(
            "results/E2248",SOURCE,SHA,previous.LAYOUT)
    assert spec["source"] not in spec["bindings"]
    out = resolved(spec["out"])
    admitted, hashing = set(), set()
    install_guard(spec_path,out,admitted,hashing)
    for p,h in spec["bindings"].items():
        f=resolved(p)
        hashing.add(f)
        assert hashlib.sha256(f.read_bytes()).hexdigest()==h,p
        hashing.remove(f)
    assert not list(out.glob("*failure.json"))
    parent=None
    if phase!="producer":
        prev="producer" if phase=="auditor" else "auditor"
        parent=json.loads((out/(prev+"_receipt.json")).read_bytes())
        assert parent["freeze"]==freeze and parent["status"]=="PASS"
    previous.save(out/(phase+"_started.json"),dict(freeze=freeze,phase=phase))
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
                file=resolved(path)
                admitted.add(file)
                try:return file.read_bytes()
                finally:admitted.remove(file)

            def checkpoint(cohort):
                nonlocal peak
                peak=max(peak,previous.working_set())
                assert peak<512*1024**2 and time.monotonic()-started<300
                progress.write(json.dumps(dict(cohort=cohort,seconds=round(time.monotonic()-started,3)))+"\n")
                progress.flush()

            if phase=="verify":
                payload=(out/"producer_output.json.gz").read_bytes()
                assert hashlib.sha256(payload).hexdigest()==parent["sha256"]
                packet=json.loads(gzip.decompress(payload))
                assert packet["role"]=="DERIVED_TRAIN_LOCAL_DICTIONARY"
                records=packet["records"]
                provenance=packet["provenance"]
            else:
                shape, folds=[json.loads(read(path,"SPLIT_OR_FOLD")) for path in spec["metadata"]]
                raw=read(spec["source"],"INVENTED" if spec["owned"] else "NEW_E2246_TRAIN_ARCHIVE")
                assert hashlib.sha256(raw).hexdigest()==spec["sha256"]
                source=json.loads(gzip.decompress(raw))
                assert source["source_role"]=="DERIVED_TRAIN_CANONICAL_FAMILY_CERTIFICATES"
                frames=source["original_frames"]
                matched, disposition=previous.common.match_locations(frames,shape,folds["folds"],phase=="auditor")
                assert disposition==source["disposition"]
                assert [len(frames[v]) for v in science.VIEWS]==[682,1575]
                assert sum(len(r["text"].split()) for rs in frames.values() for r in rs)==17676
                assert all(len(matched[v])==679 for v in science.VIEWS)
                digests={v:previous.common.qualified.old.base.digest(rs) for v,rs in matched.items()}
                assert digests==source["matched_record_digests"]
                records=science.extract(matched,source["graphs"],phase=="auditor")
                provenance=dict(original_sha256=spec["sha256"],matched=digests,
                                disposition_sha256=signature(disposition),edge_tables_sha256=signature(source["graphs"]))
            result=science.evaluate(records,phase!="producer",checkpoint)
            if spec["owned"]:assert result["outcome"]==SCENARIOS[spec["scenario"]],result["outcome"]
            candidate=dict(role="DERIVED_TRAIN_LOCAL_DICTIONARY",records=records,provenance=provenance,result=result)
            payload=gzip.compress(json.dumps(candidate,sort_keys=True,separators=(",",":")).encode(),mtime=0,compresslevel=4)
            digest=hashlib.sha256(payload).hexdigest()
            if phase!="verify":
                with (out/(phase+"_output.json.gz")).open("xb") as f:f.write(payload)
            if parent:assert digest==parent["sha256"]
            checkpoint("COMPLETE")
            assert sum(p.stat().st_size for p in out.iterdir() if p.is_file())<64*1024**2
            receipt=dict(status="PASS",freeze=freeze,sha256=digest,outcome=result["outcome"],original_reads=int(phase!="verify"),
                         metadata_reads=2*int(phase!="verify"),checker_new_record_projection_reads=int(phase=="verify"),
                         protected_reads=0,seconds=time.monotonic()-started,peak_sampled_bytes=peak)
            previous.save(out/(phase+"_receipt.json"),receipt)
            print(json.dumps(receipt),flush=True)
    except BaseException as error:
        previous.save(out/(phase+"_original_failure.json"),dict(error=repr(error),exposures=exposures))
        raise


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=("producer","auditor","verify"))
    parser.add_argument("--spec",required=True)
    parser.add_argument("--freeze",required=True)
    args=parser.parse_args()
    run(args.phase,args.spec,args.freeze)
