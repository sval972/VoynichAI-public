"""Bounded two-pass historical calibration, with output-only reconstruction."""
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
from src.statistics import annotated_dictionary as study
from tools import run_lemma_control as previous
from tools.profile_cell_runner import install_guard,resolved

BASE="results/preparation/20261123_gothic_dictionary"
SOURCE=BASE+"/train2/body.bin"
SHA="328b605afa4d7f962e5840eb820723ce661b24ded68dfee482d590defe850639"


def run(phase,spec_path,freeze):
    started=time.monotonic()
    raw=resolved(spec_path).read_bytes()
    assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
    assert subprocess.check_output(["git","show",freeze+":"+spec_path])==raw
    spec=json.loads(raw)
    if spec["owned"]:
        assert (spec["source"],spec["out"])==(BASE+"/invented.conllu.gz",BASE+"/qualification") and spec["sha256"]!=SHA
    else:assert (spec["source"],spec["sha256"],spec["out"])==(SOURCE,SHA,"results/E2250")
    assert spec["source"] not in spec["bindings"]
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
        prev="producer" if phase=="auditor" else "auditor"
        parent=json.loads((out/(prev+"_receipt.json")).read_bytes())
        assert parent["status"]=="PASS" and parent["freeze"]==freeze
    previous.save(out/(phase+"_started.json"),dict(freeze=freeze,phase=phase))
    source_reads=0
    peak=0
    try:
        with (out/(phase+"_progress.jsonl")).open("x",encoding="utf8") as progress:
            def checkpoint(stage):
                nonlocal peak
                peak=max(peak,previous.working_set())
                assert peak<512*1024**2 and time.monotonic()-started<300
                progress.write(json.dumps(dict(stage=stage,elapsed=time.monotonic()-started))+"\n")
                progress.flush()
            if phase=="verify":
                raw=(out/"producer_output.json.gz").read_bytes()
                assert hashlib.sha256(raw).hexdigest()==parent["sha256"]
                packet=json.loads(gzip.decompress(raw))
                assert packet["role"]=="EXTERNAL_HISTORICAL_HEADWORD_EDGE_COUNTS"
                records=packet["records"]
            else:
                f=resolved(spec["source"])
                previous.save(out/(phase+"_admission.json"),dict(path=spec["source"],sha256=spec["sha256"],
                              role="INVENTED" if spec["owned"] else "EXTERNAL_HISTORICAL_DESIGNATED_TRAIN"))
                source_reads=1
                allowed.add(f)
                try:raw=f.read_bytes()
                finally:allowed.remove(f)
                assert hashlib.sha256(raw).hexdigest()==spec["sha256"]
                if spec["owned"]:raw=gzip.decompress(raw)
                else:assert len(raw)==3310717
                records=study.labeled_sentences(raw,phase=="auditor")
                del raw
            checkpoint("SOURCE_PROJECTION")
            result=study.evaluate(records,phase!="producer",checkpoint)
            if spec["owned"]:
                assert result["outcome"]==spec["expected_outcome"] and result["positive_only_outcome"]==spec["expected_sensitivity"]
            candidate=dict(role="EXTERNAL_HISTORICAL_HEADWORD_EDGE_COUNTS",source_sha256=spec["sha256"],
                           records=records,result=result)
            payload=gzip.compress(json.dumps(candidate,sort_keys=True,separators=(",",":"),
                                              ensure_ascii=False).encode("utf8"),mtime=0,compresslevel=4)
            digest=hashlib.sha256(payload).hexdigest()
            if phase!="verify":
                with (out/(phase+"_output.json.gz")).open("xb") as f:f.write(payload)
            if parent:assert parent["sha256"]==digest
            checkpoint("COMPLETE")
            assert sum(f.stat().st_size for f in out.iterdir() if f.is_file())+spec["source_bytes"]<160*1024**2
            receipt=dict(status="PASS",outcome=result["outcome"],freeze=freeze,sha256=digest,
                         original_semantic_reads=source_reads,new_record_copy_reads=int(phase=="verify"),
                         protected_reads=0,manuscript_reads=0,seconds=time.monotonic()-started,peak_sampled_bytes=peak)
            previous.save(out/(phase+"_receipt.json"),receipt)
            print(json.dumps(receipt),flush=True)
    except BaseException as error:
        previous.save(out/(phase+"_original_failure.json"),dict(error=repr(error),original_reads=source_reads))
        raise


if __name__=="__main__":
    args=argparse.ArgumentParser()
    args.add_argument("phase",choices=("producer","auditor","verify"))
    args.add_argument("--spec",required=True)
    args.add_argument("--freeze",required=True)
    a=args.parse_args()
    run(a.phase,a.spec,a.freeze)
