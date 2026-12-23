"""Frozen single-archive study of neighboring contexts on held physical groups."""
import argparse
import gzip
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import relative_context as model
from tools import common_near_study as common
from tools.prepare_unit_edit_reference import working_set
from tools.profile_cell_runner import compare,install_guard,resolved

PREP="results/preparation/20261123_relative_context"
NATIVE="results/E2242/producer.json.gz"
HASH="720ead12b379b0c3265c04e87bcffcd1e996b0260df0b6e9b571898d35d4306d"
VIEWS=("ZL_EVA","IT_EVA")
LAYOUT=["data/metadata/folio_split.json","data/metadata/E005_development_folds.json"]


def save(path,data):
    with path.open("x",encoding="utf8") as f:json.dump(data,f,indent=2,sort_keys=True)


def compute(frames,split,folds,audit):
    matched,disposition=common.match_locations(frames,split,folds,audit)
    assert [len(frames[v]) for v in VIEWS]==[682,1575]
    assert sum(len(r["text"].split()) for rs in frames.values() for r in rs)==17676
    assert [len(matched[v]) for v in VIEWS]==[679,679]
    assert [sum(len(r["text"].split()) for r in matched[v]) for v in VIEWS]==[4968,5023]
    assert all(len({r["group"] for r in matched[v]})==43 for v in VIEWS)
    assessments={};books={};digests={}
    for v in VIEWS:
        digests[v]=common.qualified.old.base.digest(matched[v])
        books[v]=model.evaluate(matched[v],audit)
        assessments[v]=model.assess(books[v],audit)
    statuses=[a["status"] for a in assessments.values()]
    if "INSUFFICIENT_SUPPORT" in statuses:outcome="UNASSESSABLE_CONTEXT_TRANSFER"
    elif all(s=="POSITIVE" for s in statuses) and all(a["tests"]["RELATIVE_BASE"]["status"]=="POSITIVE" for a in assessments.values()):outcome="RELATIVE_CONTEXT_RETAINED"
    elif all(s=="NEGATIVE" for s in statuses):outcome="MATCHED_CONTEXT_ADVANTAGE"
    elif all(s=="EQUIVALENT" for s in statuses):outcome="WITHIN_BAND"
    else:outcome="OPEN_OR_MIXED"
    return dict(source_role="DERIVED_TRAIN_RELATIVE_CONTEXT",original_frames=frames,disposition=disposition,
                matched_record_digests=digests,books=books,assessment=assessments,outcome=outcome)


def run(phase,spec_path,freeze):
    begin=time.monotonic()
    spec_raw=resolved(spec_path).read_bytes()
    assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
    assert subprocess.check_output(["git","show",freeze+":"+spec_path])==spec_raw
    spec=json.loads(spec_raw)
    if spec["owned"]:
        assert spec["out"]==PREP+"/qualified" and spec["source"]==PREP+"/invented_main.json.gz" and spec["sha256"]!=HASH
        assert spec["metadata"]==[PREP+"/split.json",PREP+"/folds.json"]
    else:
        assert spec["source"]==NATIVE and spec["sha256"]==HASH and spec["metadata"]==LAYOUT and spec["out"]=="results/E2245"
    out=resolved(spec["out"])
    allowed,hashing=set(),set()
    install_guard(spec_path,out,allowed,hashing)
    for name,digest in spec["bindings"].items():
        p=resolved(name);hashing.add(p)
        assert hashlib.sha256(p.read_bytes()).hexdigest()==digest,name
        hashing.remove(p)
    assert not list(out.glob("*failure.json"))
    if phase!="producer":
        prev="producer" if phase=="auditor" else "auditor"
        prior=json.loads((out/(prev+"_receipt.json")).read_bytes())
        assert prior["freeze"]==freeze and prior["status"]=="PASS"
    save(out/(phase+"_started.json"),dict(phase=phase,freeze=freeze))
    exposure=[]
    try:
        with (out/(phase+"_admissions.jsonl")).open("x",encoding="utf8") as journal:
            def read(name,role):
                path=resolved(name)
                entry=dict(path=name,role=role)
                journal.write(json.dumps(entry)+"\n");journal.flush();exposure.append(entry)
                allowed.add(path)
                try:return path.read_bytes()
                finally:allowed.remove(path)
            split,info=[json.loads(read(name,"LAYOUT")) for name in spec["metadata"]]
            if phase=="verify":
                pr=json.loads((out/"producer_receipt.json").read_bytes())
                raw=(out/"producer_output.json.gz").read_bytes()
                assert hashlib.sha256(raw).hexdigest()==pr["sha256"]
                source=json.loads(gzip.decompress(raw))
                assert source["source_role"]=="DERIVED_TRAIN_RELATIVE_CONTEXT"
            else:
                raw=read(spec["source"],"INVENTED_MAIN" if spec["owned"] else "NEW_E2242_TRAIN_MAIN")
                assert hashlib.sha256(raw).hexdigest()==spec["sha256"]
                source=json.loads(gzip.decompress(raw))
                assert source["source_role"]=="DERIVED_TRAIN_PALETTE_RELATIVE_COUNTS" and source["protected_access"] is False
            result=compute(source["original_frames"],split,info["folds"],phase!="producer")
            assert result["matched_record_digests"]==source["matched_record_digests"]
            if phase!="verify":assert result["disposition"]==source["matching_disposition"]
            if phase=="verify":
                delta=compare(source,result);digest=pr["sha256"]
            else:
                payload=gzip.compress(json.dumps(result,sort_keys=True,separators=(",",":"),allow_nan=False).encode(),mtime=0)
                with (out/(phase+"_output.json.gz")).open("xb") as f:f.write(payload)
                digest=hashlib.sha256(payload).hexdigest()
                delta=compare(json.loads(gzip.decompress((out/"producer_output.json.gz").read_bytes())),result) if phase=="auditor" else None
            elapsed=time.monotonic()-begin
            memory=working_set()
            assert elapsed<300 and memory<512*1024**2
            assert sum(p.stat().st_size for p in out.iterdir() if p.is_file())<128*1024**2
            receipt=dict(status="PASS",freeze=freeze,outcome=result["outcome"],assessment=result["assessment"],
                         sha256=digest,original_reads=int(phase!="verify"),metadata_reads=2,delta=delta,
                         seconds=elapsed,sampled_bytes=memory,protected_reads=0)
            save(out/(phase+"_receipt.json"),receipt)
            print(json.dumps({k:v for k,v in receipt.items() if k!="assessment"}))
    except BaseException as e:
        save(out/(phase+"_original_failure.json"),dict(type=type(e).__name__,detail=str(e),exposure=exposure))
        raise


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=("producer","auditor","verify"))
    p.add_argument("--spec",required=True)
    p.add_argument("--freeze",required=True)
    a=p.parse_args()
    run(a.phase,a.spec,a.freeze)
