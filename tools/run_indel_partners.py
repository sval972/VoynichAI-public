"""Frozen exact-margin and predictive partner comparison on paired TRAIN ledgers."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from collections import Counter
from fractions import Fraction

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import indel_partners as study
from tools import run_mixed_dictionary as parent
from tools.profile_cell_runner import install_guard,resolved

PREP="results/preparation/20261123_indel_partners"
SOURCE="results/E2249/producer_output.json.gz"
SHA="e1cff35d5cf73a9361e5d0681715ca8ece80a8c259bd916a76d2385ac37ed82b"
LAYOUT=["data/metadata/folio_split.json","data/metadata/E005_development_folds.json"]
CONTROL=("persistent","independent","forced")


def known(result,rows,folds):
    for j,v in enumerate(study.VIEWS):
        for key,cert in result["views"][v]["certificates"].items():
            edges=Counter()
            for r in rows:
                if folds[r[0]]!=int(key):edges.update(r[j+1])
            means={(a,b):Fraction(n,d) for a,b,n,d in cert["expectations"]}
            for comp in cert["components"]:
                pairs=[(a,b) for a,b,_ in comp["edges"]]
                rs=sorted({a for a,b in pairs});cs=sorted({b for a,b in pairs})
                total=sum(edges[e] for e in pairs)
                if len(pairs)!=4:
                    assert comp["tables"]==1 and comp["overlap"]==total
                    assert all(means[e]==edges[e] for e in pairs)
                    continue
                assert len(rs)==len(cs)==2
                rr=sum(edges[rs[0],c] for c in cs)
                cc=sum(edges[r,cs[0]] for r in rs)
                low=max(0,rr+cc-total);high=min(rr,cc)
                assert comp["tables"]==high-low+1
                assert all(means[r,c]==Fraction(sum(edges[r,y] for y in cs)*sum(edges[x,c] for x in rs),total)
                           for r in rs for c in cs)
                overlaps=[]
                for x in (low,high):
                    table=[x,rr-x,cc-x,total-rr-cc+x]
                    overlaps.append(sum(min(n,edges[e]) for n,e in zip(table,[(r,c) for r in rs for c in cs])))
                assert comp["overlap"]==min(overlaps)


def run(phase,spec_path,freeze):
    start=time.monotonic()
    raw=resolved(spec_path).read_bytes()
    assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
    assert subprocess.check_output(["git","show",freeze+":"+spec_path])==raw
    spec=json.loads(raw)
    if spec["owned"]:
        assert spec["scenario"] in CONTROL and not spec["only_margins"]
        base=PREP+"/"+spec["scenario"]
        assert (spec["source"],spec["out"],spec["metadata"])==(base+"/invented.json.gz",base+"/qualification",
                                                              [base+"/split.json",base+"/folds.json"])
        assert spec["sha256"]!=SHA
    else:
        assert (spec["source"],spec["sha256"],spec["out"],spec["metadata"])==(SOURCE,SHA,"results/E2251",LAYOUT)
        assert spec["readiness_decision"] in spec["bindings"]
    assert spec["source"] not in spec["bindings"]
    out=resolved(spec["out"]);admitted=set();hashing=set()
    install_guard(spec_path,out,admitted,hashing)
    for name,h in spec["bindings"].items():
        f=resolved(name)
        hashing.add(f)
        assert hashlib.sha256(f.read_bytes()).hexdigest()==h,name
        hashing.remove(f)
    assert not list(out.glob("*failure.json"))
    prior=None
    if phase!="producer":
        prev="producer" if phase=="auditor" else "auditor"
        prior=json.loads((out/(prev+"_receipt.json")).read_bytes())
        assert prior["freeze"]==freeze and prior["status"]=="PASS"
    save=parent.local.previous.save
    save(out/(phase+"_started.json"),dict(freeze=freeze,phase=phase))
    exposures=[];peak=0
    try:
        with (out/(phase+"_admissions.jsonl")).open("x",encoding="utf8") as journal, (
                out/(phase+"_progress.jsonl")).open("x",encoding="utf8") as progress:
            def read(name,role):
                assert name not in exposures
                exposures.append(name)
                journal.write(json.dumps(dict(path=name,role=role))+"\n")
                journal.flush()
                f=resolved(name)
                admitted.add(f)
                try:return f.read_bytes()
                finally:admitted.remove(f)

            def checkpoint(view,fold):
                nonlocal peak
                peak=max(peak,parent.local.previous.working_set())
                assert peak<512*1024**2 and time.monotonic()-start<300
                progress.write(json.dumps(dict(view=view,fold=fold,elapsed=time.monotonic()-start))+"\n")
                progress.flush()
            if phase=="verify":
                raw=(out/"producer_output.json.gz").read_bytes()
                assert hashlib.sha256(raw).hexdigest()==prior["sha256"]
                packet=json.loads(gzip.decompress(raw))
                assert packet["role"]=="DERIVED_TRAIN_INDEL_PARTNERS"
                split=packet["scoped_split"];folds=packet["scoped_folds"]
            else:
                split,foldfile=[json.loads(read(name,"LAYOUT")) for name in spec["metadata"]]
                folds=foldfile["folds"]
                raw=read(spec["source"],"INVENTED" if spec["owned"] else "NEW_E2249_TRAIN")
                assert hashlib.sha256(raw).hexdigest()==spec["sha256"]
                packet=json.loads(gzip.decompress(raw))
                assert packet["role"]=="DERIVED_TRAIN_MIXED_DICTIONARIES"
            records=packet["records"]
            provenance=packet["provenance"]
            groups,rows=parent.study.unpack(records,split,provenance)
            scoped={g:split[g] for g in groups}
            assert scoped==packet["scoped_split"] and {folds[g] for g in groups}==set(range(5))
            assert [sum(sum(r[j].values()) for r in rows) for j in (1,2)]==[371,390]
            result=study.evaluate(groups,rows,folds,phase!="producer",spec["only_margins"],checkpoint)
            if spec["owned"]:known(result,rows,folds)
            data=dict(role="DERIVED_TRAIN_INDEL_PARTNERS",records=records,provenance=provenance,
                      scoped_split=scoped,scoped_folds={g:folds[g] for g in groups},result=result)
            payload=gzip.compress(json.dumps(data,sort_keys=True,separators=(",",":")).encode(),mtime=0,compresslevel=4)
            digest=hashlib.sha256(payload).hexdigest()
            if phase!="verify":
                with (out/(phase+"_output.json.gz")).open("xb") as f:f.write(payload)
            if prior:assert digest==prior["sha256"]
            checkpoint("BOTH","COMPLETE")
            assert sum(f.stat().st_size for f in out.iterdir() if f.is_file())<96*1024**2
            receipt=dict(status="PASS",freeze=freeze,sha256=digest,identifiability=result["identifiability"],
                         forecast_status=result["forecast_status"],original_reads=int(phase!="verify"),
                         metadata_reads=2*int(phase!="verify"),new_copy_reads=int(phase=="verify"),
                         protected_reads=0,seconds=time.monotonic()-start,peak_sampled_bytes=peak)
            save(out/(phase+"_receipt.json"),receipt);print(json.dumps(receipt),flush=True)
    except BaseException as error:
        save(out/(phase+"_original_failure.json"),dict(error=repr(error),exposures=exposures))
        raise


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=("producer","auditor","verify"))
    parser.add_argument("--spec",required=True)
    parser.add_argument("--freeze",required=True)
    args=parser.parse_args()
    run(args.phase,args.spec,args.freeze)
