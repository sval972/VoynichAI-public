"""Guarded producer, auditor and emitted-output reconstruction for canonical family bounds."""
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
from src.statistics import canonical_families as science
from tools import run_relative_context as previous
from tools.profile_cell_runner import install_guard,resolved

PREP="results/preparation/20261123_canonical_families"
SOURCE="results/E2245/producer_output.json.gz"
SHA="68ac634ea5c0f065214c593f4a2be58d07c2c5d66277e7960a7ba5e3e4a540d8"


def compute(source,split,folds,audit,budget,progress):
    frames=source["original_frames"]
    matched,disp=previous.common.match_locations(frames,split,folds,audit)
    assert disp==source["disposition"]
    assert [len(frames[v]) for v in previous.VIEWS]==[682,1575]
    assert sum(len(r["text"].split()) for rs in frames.values() for r in rs)==17676
    assert [len(matched[v]) for v in previous.VIEWS]==[679,679]
    assert [sum(len(r["text"].split()) for r in matched[v]) for v in previous.VIEWS]==[4968,5023]
    digest={v:previous.common.qualified.old.base.digest(rs) for v,rs in matched.items()}
    assert digest==source["matched_record_digests"]
    graphs={};results={}
    for v,rs in matched.items():
        graphs[v]=science.counts(rs,audit)
        assert len(graphs[v])==43
        def checkpoint(group,c):
            info=dict(view=v,deleted=group,**{k:c[k] for k in ("total","edges","lower","upper")})
            progress.write(json.dumps(info)+"\n");progress.flush();budget()
        results[v]=science.evaluate(graphs[v],audit,budget,checkpoint)
    statuses={r["status"] for r in results.values()}
    outcome=next(iter(statuses)) if len(statuses)==1 else ("INSUFFICIENT_SUPPORT" if "INSUFFICIENT_SUPPORT" in statuses else "OPEN_OR_MIXED")
    return dict(source_role="DERIVED_TRAIN_CANONICAL_FAMILY_CERTIFICATES",original_frames=frames,
                matched_record_digests=digest,disposition=disp,graphs=graphs,results=results,outcome=outcome)


def run(phase,spec_path,freeze):
    start=time.monotonic()
    spec_raw=resolved(spec_path).read_bytes()
    assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
    assert subprocess.check_output(["git","show",freeze+":"+spec_path])==spec_raw
    spec=json.loads(spec_raw);out=resolved(spec["out"])
    if spec["owned"]:
        assert spec["out"]==PREP+"/qualification" and spec["source"]==PREP+"/invented.json.gz" and spec["sha256"]!=SHA
        assert spec["metadata"]==[PREP+"/split.json",PREP+"/folds.json"]
    else:assert (spec["out"],spec["source"],spec["sha256"],spec["metadata"])==("results/E2246",SOURCE,SHA,previous.LAYOUT)
    allowed,hashing=set(),set()
    install_guard(spec_path,out,allowed,hashing)
    for name,digest in spec["bindings"].items():
        path=resolved(name);hashing.add(path)
        assert hashlib.sha256(path.read_bytes()).hexdigest()==digest,name
        hashing.remove(path)
    assert not list(out.glob("*failure.json"))
    if phase!="producer":
        prior=json.loads((out/(("producer" if phase=="auditor" else "auditor")+"_receipt.json")).read_bytes())
        assert prior["freeze"]==freeze and prior["status"]=="PASS"
    previous.save(out/(phase+"_started.json"),dict(phase=phase,freeze=freeze))
    peak=0;last=0.;exposures=[]
    def budget():
        nonlocal peak,last
        now=time.monotonic()
        if now-last>.1:
            peak=max(peak,previous.working_set());last=now
            assert now-start<300 and peak<512*1024**2
    try:
        with (out/(phase+"_admissions.jsonl")).open("x",encoding="utf8") as journal, (out/(phase+"_progress.jsonl")).open("x",encoding="utf8") as progress:
            def read(path,role):
                info=dict(path=path,role=role);exposures.append(info)
                journal.write(json.dumps(info)+"\n");journal.flush()
                p=resolved(path);allowed.add(p)
                try:return p.read_bytes()
                finally:allowed.remove(p)
            split,folds=[json.loads(read(name,"LAYOUT")) for name in spec["metadata"]]
            if phase=="verify":
                pr=json.loads((out/"producer_receipt.json").read_bytes())
                raw=(out/"producer_output.json.gz").read_bytes()
                assert hashlib.sha256(raw).hexdigest()==pr["sha256"]==prior["sha256"]
                source=json.loads(gzip.decompress(raw))
                assert source["source_role"]=="DERIVED_TRAIN_CANONICAL_FAMILY_CERTIFICATES"
            else:
                raw=read(spec["source"],"INVENTED_MAIN" if spec["owned"] else "NEW_E2245_TRAIN_MAIN")
                assert hashlib.sha256(raw).hexdigest()==spec["sha256"]
                source=json.loads(gzip.decompress(raw))
                assert source["source_role"]=="DERIVED_TRAIN_RELATIVE_CONTEXT"
            result=compute(source,split,folds["folds"],phase!="producer",budget,progress)
            if phase=="verify":
                assert source==result
                digest=pr["sha256"]
            else:
                payload=gzip.compress(json.dumps(result,sort_keys=True,separators=(",",":")).encode(),mtime=0,compresslevel=4)
                with (out/(phase+"_output.json.gz")).open("xb") as dst:dst.write(payload)
                digest=hashlib.sha256(payload).hexdigest()
                if phase=="auditor":assert digest==prior["sha256"]
            peak=max(peak,previous.working_set());elapsed=time.monotonic()-start
            assert elapsed<300 and peak<512*1024**2 and sum(p.stat().st_size for p in out.iterdir() if p.is_file())<128*1024**2
            receipt=dict(status="PASS",freeze=freeze,sha256=digest,outcome=result["outcome"],original_reads=int(phase!="verify"),
                         metadata_reads=2,protected_reads=0,seconds=elapsed,peak_sampled_bytes=peak)
            previous.save(out/(phase+"_receipt.json"),receipt);print(json.dumps(receipt))
    except BaseException as e:
        previous.save(out/(phase+"_original_failure.json"),dict(type=type(e).__name__,detail=str(e),exposures=exposures))
        raise


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("phase",choices=("producer","auditor","verify"))
    p.add_argument("--spec",required=True);p.add_argument("--freeze",required=True)
    args=p.parse_args();run(args.phase,args.spec,args.freeze)
