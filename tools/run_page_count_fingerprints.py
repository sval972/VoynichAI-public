"""Authentic cipher TRAIN-only count calibration with delayed documentary scoring."""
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
from src.statistics import copiale_count_key as study, page_count_fingerprints as fingerprints
from tools.profile_cell_runner import install_guard
from tools.run_triple_rank_substitutions import write,encode

SPEC="experiments/E2342_PAGE_COUNT_FINGERPRINTS.md"
TRAIN="results/E684/v1/TRAIN_INPUT/selected_training_rows.jsonl.gz"
LEDGER="results/E675/v1/INPUT/all_body_pair_count_ledger.jsonl.gz"
KEY="results/E683/v1/SOURCE/supplied_code_relation.json"
HASHES={TRAIN:"a1c03f87ea28035db48c9487120193c831fad732a53b36a3744e6290625e69ad",
        LEDGER:"00ccca1d3ed2c05065e4b9526d54600662bf6ccc2cd6acd5f478a09abd1d293d",
        KEY:"895e16a07ac0130fae764d590aa5b5f95ba7c53a265b24a3ec3cc766e8a014a1"}


def run(phase,freeze):
    assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
    for name in (SPEC,"tools/run_page_count_fingerprints.py","src/statistics/page_count_fingerprints.py","src/statistics/copiale_count_key.py",
                 "src/statistics/answer_count_projection.py","tools/profile_cell_runner.py","tools/run_triple_rank_substitutions.py"):
        assert (ROOT/name).read_bytes()==subprocess.check_output(["git","show",freeze+":"+name])
    out=ROOT/"results/E2342"
    out.mkdir(exist_ok=True)
    allow=set()
    install_guard(SPEC,out,allow,set())
    assert not list(out.glob("*failure.json"))
    audit=phase=="auditor"
    if audit:
        previous=json.loads((out/"producer_receipt.json").read_bytes())
        assert previous["freeze"]==freeze
    start=time.monotonic()
    write(out/(phase+"_started.json"),dict(freeze=freeze))
    try:
        with (out/(phase+"_admissions.jsonl")).open("xb") as journal:
            def open_source(name,role):
                journal.write(encode(dict(path=name,historical_sha256=HASHES[name],role=role))+b"\n")
                journal.flush()
                p=ROOT/name
                allow.add(p)
                try:return p.open("rb",buffering=0)
                finally:allow.remove(p)
            with open_source(TRAIN,"TRAIN_ONLY_MANIFEST") as f:
                raw=f.read()
            assert hashlib.sha256(raw).hexdigest()==HASHES[TRAIN]
            manifest=list(map(json.loads,gzip.decompress(raw).splitlines()))
            assert len(manifest)==1238 and {r["page_id"] for r in manifest}==set(range(1,74))
            selected=[r for r in manifest if r["page_id"]<=60]
            assert [r["row_index"] for r in selected]==list(range(len(selected)))
            assert sorted(r["page_id"] for r in selected)==[r["page_id"] for r in selected]
            assert all(r["view"]==study.VIEW and r["parent_pair"]["pair_role"]=="BODY_FORMAT_CORRESPONDENCE_CANDIDATE"
                       and int(r["parent_pair"]["page_id"])==r["page_id"] for r in selected)
            del manifest,raw
            digests=[r["target_row_blob_sha256"] for r in selected]
            receipt={}
            rows=[]
            with open_source(LEDGER,"AUTHENTICATED_COMPRESSED_PREFIX_ONLY") as stream:
                iterator=study.authenticated_prefix(stream,digests,receipt)
                for trusted,blob in zip(selected,iterator,strict=True):
                    r=json.loads(blob)
                    assert r["row_index"]==trusted["row_index"] and r["parent_pair"]==trusted["parent_pair"]
                    x=Counter(dict(r["cipher_code_counts"]))
                    assert sorted(x.items())==[tuple(v) for v in r["cipher_code_counts"]] and all(n>0 for n in x.values())
                    answer=r["answer_views"][study.VIEW]["projected_text"]
                    assert answer==trusted["projected_training_text"]
                    rows.append((trusted["page_id"],x,Counter(answer)))
            receipt["rows_sha256"]=hashlib.sha256(encode(digests)).hexdigest()
            write(out/(phase+"_prefix.json"),receipt)
            fits={}
            contexts={}
            for h in (0,1):
                candidates,contexts[h]=fingerprints.fit(rows,h,audit)
                for mode,fit in candidates.items():
                    fits[h,mode]=fit
                    write(out/(phase+f"_fit_{h}_{mode}.json"),fit)
                assert time.monotonic()-start<600
            with open_source(KEY,"LATE_DOCUMENTARY_SCORING_ONLY") as f:
                raw=f.read()
            assert hashlib.sha256(raw).hexdigest()==HASHES[KEY]
            key=json.loads(raw)
            assert len(key)==79
            summary={}
            for h in (0,1):
                panel={m:study.score(rows,h,fits[h,m],key) for m in ("TOTAL","MOMENTS","WRONG_TOTAL","WRONG_MOMENTS")}
                for m in ("TOTAL","MOMENTS"):
                    item=panel[m]
                    item["passes"]=(item["types"]>=20 and contexts[h]["moved_pages"]>=15 and
                        all(item[k]>=.70 and item[k]-panel["WRONG_"+m][k]>=.20
                            for k in ("type_rate","held_rate")))
                summary[str(h)]=panel
            output=dict(summary=summary,prefix=receipt,rows=len(rows),pages=60,contexts=contexts)
            write(out/(phase+"_summary.json"),output)
            digest=hashlib.sha256(encode(output)).hexdigest()
            if audit:
                assert previous["sha256"]==digest
                for (h,m),fit in fits.items():
                    assert (out/f"producer_fit_{h}_{m}.json").read_bytes()==encode(fit)
            write(out/(phase+"_receipt.json"),dict(freeze=freeze,sha256=digest,seconds=time.monotonic()-start))
            print({h:{m:(r["type_rate"],r["held_rate"]) for m,r in v.items()} for h,v in summary.items()})
    except BaseException as exc:
        write(out/(phase+"_failure.json"),dict(kind=type(exc).__name__,unfinished_passes_retired=True))
        raise


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=("producer","auditor"))
    p.add_argument("--freeze",required=True)
    a=p.parse_args()
    run(a.phase,a.freeze)
