"""Audited, single-pass input and new-output verification for the historical control."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import lemma_control as science
from tools.prepare_unit_edit_reference import working_set
from tools.profile_cell_runner import compare,install_guard,resolved

PREP="results/preparation/20261123_ittb"
NATIVE_SOURCE=PREP+"/train2/body.bin"
NATIVE_SHA="219ab53807a4a02c97bc1851af2fd83ab514ddbfbc1274dfa75e6cc543cd4c7e"


def save(path,obj):
    with path.open("x",encoding="utf8") as f:json.dump(obj,f,indent=2,sort_keys=True,allow_nan=False)


def aggregate(records,output,audit,budget):
    seen=set()
    types=set()
    row_counts=Counter()
    possible=0
    compact=[]
    all_counts=[0]*6
    matched_counts=[0]*6
    for ordinal,r in enumerate(records):
        assert r["source_id"] not in seen and r["ordinal"]==ordinal and r["block"]==ordinal//100
        seen.add(r["source_id"])
        assert len({d[1] for d in r["dispositions"]})==len(r["dispositions"])
        eligible_ids={int(d[1]) for d in r["dispositions"] if d[2]=="eligible"}
        row_counts.update(d[2] for d in r["dispositions"])
        assert len(r["all_counts"])==6 and r["possible_strata"]>=len(r["strata"])
        possible+=r["possible_strata"]
        all_counts=[x+y for x,y in zip(all_counts,r["all_counts"])]
        stmt=[0]*6
        for anchor,form,pos,*counts in r["strata"]:
            assert anchor in eligible_ids and form.isalpha() and pos!="_"
            types.add(form)
            assert len(counts)==6
            stmt=[x+y for x,y in zip(stmt,counts)]
        assert all(x<=y for x,y in zip(stmt,r["all_counts"]))
        matched_counts=[x+y for x,y in zip(matched_counts,stmt)]
        if r["strata"]:compact.append(dict(ordinal=ordinal,block=ordinal//100,strata=r["strata"]))
        if output is not None:output.write((json.dumps(r,ensure_ascii=False,separators=(",",":"),sort_keys=True)+"\n").encode("utf8"))
        if ordinal%500==0:budget()
    assert seen
    results=science.assessment(dict(sentences=compact,distinct_informative_anchors=len(types)),audit)
    return dict(assessment=results,sentences=len(seen),source_blocks=(len(seen)+99)//100,
                row_dispositions=dict(row_counts),possible_strata=possible,
                informative_strata=sum(len(c["strata"]) for c in compact),all_counts=all_counts,matched_counts=matched_counts)


def run(phase,spec_path,freeze):
    started=time.monotonic()
    spec_raw=resolved(spec_path).read_bytes()
    assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
    assert subprocess.check_output(["git","show",freeze+":"+spec_path])==spec_raw
    spec=json.loads(spec_raw)
    if spec["owned"]:
        assert spec["out"]==PREP+"/qualification" and spec["source"]==PREP+"/invented.conllu.gz"
        assert spec["sha256"]!=NATIVE_SHA
    else:
        assert spec["source"]==NATIVE_SOURCE and spec["sha256"]==NATIVE_SHA and spec["out"]=="results/E2244"
    out=resolved(spec["out"])
    admitted,hashing=set(),set()
    install_guard(spec_path,out,admitted,hashing)
    for name,digest in spec["bindings"].items():
        path=resolved(name);hashing.add(path)
        assert hashlib.sha256(path.read_bytes()).hexdigest()==digest,name
        hashing.remove(path)
    assert not list(out.glob("*failure.json"))
    if phase!="producer":
        previous="producer" if phase=="auditor" else "auditor"
        prior=json.loads((out/(previous+"_receipt.json")).read_bytes())
        assert prior["status"]=="PASS" and prior["freeze"]==freeze
    save(out/(phase+"_started.json"),dict(phase=phase,freeze=freeze))
    peak=0
    def budget():
        nonlocal peak
        peak=max(peak,working_set())
        assert peak<512*1024**2 and time.monotonic()-started<300
    reads=0
    try:
        if phase=="verify":
            path=out/"producer_records.jsonl.gz"
            producer=json.loads((out/"producer_receipt.json").read_bytes())
            assert hashlib.sha256(path.read_bytes()).hexdigest()==producer["ledger_sha256"]==prior["ledger_sha256"]
            with gzip.open(path,"rb") as f:
                summary=aggregate((json.loads(line) for line in f),None,True,budget)
            ledger_sha=producer["ledger_sha256"]
        else:
            path=resolved(spec["source"])
            save(out/(phase+"_admission.json"),dict(path=spec["source"],sha256=spec["sha256"],role=spec["role"]))
            admitted.add(path);reads=1
            raw=path.read_bytes();admitted.remove(path)
            assert hashlib.sha256(raw).hexdigest()==spec["sha256"]
            if spec["owned"]:raw=gzip.decompress(raw)
            assert len(raw)<=64*1024**2
            arch=out/(phase+"_records.jsonl.gz")
            with arch.open("xb") as dest,gzip.GzipFile(filename="",fileobj=dest,mode="wb",mtime=0,compresslevel=4) as gz:
                summary=aggregate(science.analyzed_sentences(raw,phase=="auditor"),gz,phase=="auditor",budget)
            ledger_sha=hashlib.sha256(arch.read_bytes()).hexdigest()
            if phase=="auditor":assert ledger_sha==prior["ledger_sha256"]
        # Persist JSON semantics before either comparison, including numeric block keys.
        summary=json.loads(json.dumps(summary,allow_nan=False))
        delta=compare(json.loads((out/"producer_summary.json").read_bytes()),summary) if phase!="producer" else None
        save(out/(phase+"_summary.json"),summary)
        budget()
        assert sum(p.stat().st_size for p in out.iterdir() if p.is_file())<160*1024**2
        receipt=dict(status="PASS",freeze=freeze,ledger_sha256=ledger_sha,original_semantic_reads=reads,
                     protected_reads=0,seconds=time.monotonic()-started,peak_sampled_bytes=peak,delta=delta,
                     outcome=summary["assessment"]["status"])
        save(out/(phase+"_receipt.json"),receipt);print(json.dumps(receipt),flush=True)
    except BaseException as error:
        save(out/(phase+"_original_failure.json"),dict(type=type(error).__name__,detail=str(error),source_reads=reads))
        raise


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=("producer","auditor","verify"))
    parser.add_argument("--spec",required=True)
    parser.add_argument("--freeze",required=True)
    args=parser.parse_args()
    run(args.phase,args.spec,args.freeze)
