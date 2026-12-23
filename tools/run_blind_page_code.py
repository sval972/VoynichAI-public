"""Guarded line-parity certificate with independent column-rank audit."""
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
from src.statistics import unanchored_reading_code as reading, blind_page_code as study
from tools.run_leaf_return_process import SOURCES,HASHES,write,encode,install_guard

SPEC = "experiments/E2293_BLIND_PAGE_CODE.md"


def run(phase,freeze,owned):
    start = time.monotonic()
    if owned:
        base = ROOT/"results/preparation/20261123_bag_reading"/owned
        paths = [base/n for n in ("ledger.gz","profile.gz","split.json","folds.json")]
        hashes = json.loads((base/"hashes.json").read_bytes())
        assert not set(hashes) & set(HASHES)
        out = ROOT/"results/preparation/20261123_blind_page_code"/owned
    else:
        assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        modules = [SPEC, "src/statistics/blind_page_code.py","tools/run_blind_page_code.py", "src/statistics/bag_reading_code.py","tools/run_bag_reading_code.py", "tools/run_unanchored_reading_code.py", "tools/run_leaf_return_process.py",
                   "src/statistics/unanchored_reading_code.py","src/statistics/native_rewrite_transfer.py","src/statistics/page_edit_support.py","src/statistics/leaf_pairing.py",
                   "src/statistics/leaf_return_process.py","src/statistics/leaf_word_evaluation.py",
                   "src/statistics/leaf_word_generation.py","src/statistics/triple_rank_substitutions.py",
                   "tools/run_triple_rank_substitutions.py","tools/profile_cell_runner.py"]
        for name in modules:
            assert (ROOT/name).read_bytes()==subprocess.check_output(["git","show",freeze+":"+name])
        paths = [ROOT/p for p in (*SOURCES[:3],"data/metadata/E005_development_folds.json")]
        hashes = (*HASHES[:3],"a1dae35e7c85820d7b964ff8f682e4a269fcb52dc2ab833b34061bcfbb6ecf56")
        out = ROOT/"results/E2293"
    out.mkdir(parents=True,exist_ok=True)
    allowed = set()
    install_guard(SPEC,out,allowed,set())
    write(out/(phase+"_started.json"),dict(freeze=freeze))
    args = []
    with (out/(phase+"_admissions.jsonl")).open("xb") as journal:
        for i,(p,h) in enumerate(zip(paths,hashes,strict=True)):
            journal.write(encode([p.relative_to(ROOT).as_posix(),h])+b"\n")
            journal.flush()
            allowed.add(p)
            try:
                raw = p.read_bytes()
            finally:
                allowed.remove(p)
            if i==0:
                raw = gzip.decompress(raw)
            assert hashlib.sha256(raw).hexdigest()==h
            if i==1:
                raw = gzip.decompress(raw)
            args.append(json.loads(raw))
    if not owned:
        assert len(args[0])==1862
    books,folds = reading.projection(*args)
    audit = phase=="auditor"
    def save(key,value):
        data = encode(value)
        name = key+".json.gz"
        with (out/(phase+"_"+name)).open("xb") as f:
            f.write(gzip.compress(data,mtime=0))
        if audit:
            assert data==gzip.decompress((out/("producer_"+name)).read_bytes())
    summaries={}
    for view in reading.VIEWS:
        groups = {}
        evidence_by_fold = []
        for index in range(5):
            part,evidence = study.fold(books,folds,view,index,audit)
            assert not groups.keys() & part.keys()
            groups.update(part)
            evidence_by_fold.append(evidence)
            save(view+"_"+str(index),dict(groups=part,evidence=evidence))
            if time.monotonic()-start>600:
                raise TimeoutError("ten minute phase cap at fold checkpoint")
        summaries[view] = study.evaluate(groups,evidence_by_fold,2293000+reading.VIEWS.index(view))
    write(out/(phase+"_summary.json"),summaries)
    digest = hashlib.sha256(encode(summaries)).hexdigest()
    if audit:
        assert (out/"producer_summary.json").read_bytes()==encode(summaries)
    write(out/(phase+"_receipt.json"),dict(freeze=freeze,sha256=digest,seconds=round(time.monotonic()-start,2)))
    print({v:r["decision"] for v,r in summaries.items()})


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=("producer","auditor"))
    parser.add_argument("--owned",choices=("code","opaque"))
    parser.add_argument("--freeze",default="invented")
    a=parser.parse_args()
    run(a.phase,a.freeze,a.owned)
