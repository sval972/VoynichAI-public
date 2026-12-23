"""Guarded one-pass test of four-word assignments balanced at every position."""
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
from src.statistics import currier_balanced_words as study
from tools.run_leaf_return_process import SOURCES,HASHES,write,encode,install_guard

SPEC = "experiments/E2281_CURRIER_BALANCED_WORDS.md"


def run(phase,freeze,owned):
    start = time.monotonic()
    if owned:
        base = ROOT/"results/preparation/20261123_currier_balanced"/owned
        paths = [base/n for n in ("ledger.gz","profile.gz","split.json","metadata.gz","folds.json")]
        hashes = json.loads((base/"hashes.json").read_bytes())
        assert not set(hashes) & set(HASHES)
        out = base/"out"
    else:
        assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        modules = [SPEC, "tools/run_currier_balanced_words.py", "tools/run_leaf_return_process.py",
                   "src/statistics/currier_balanced_words.py","src/statistics/currier_frame_swap.py","src/statistics/leaf_pairing.py",
                   "src/statistics/leaf_return_process.py","src/statistics/leaf_word_evaluation.py",
                   "src/statistics/leaf_word_generation.py","src/statistics/triple_rank_substitutions.py",
                   "tools/run_triple_rank_substitutions.py","tools/profile_cell_runner.py"]
        for name in modules:
            assert (ROOT/name).read_bytes()==subprocess.check_output(["git","show",freeze+":"+name])
        paths = [ROOT/p for p in (*SOURCES,"data/metadata/E005_development_folds.json")]
        hashes = (*HASHES,"a1dae35e7c85820d7b964ff8f682e4a269fcb52dc2ab833b34061bcfbb6ecf56")
        out = ROOT/"results/E2281"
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
            if i in (1,3):
                raw = gzip.decompress(raw)
            args.append([json.loads(s) for s in raw.splitlines()] if i==3 else json.loads(raw))
    if not owned:
        assert len(args[0])==1862 and len(args[3])==11039
    projected,folds,log = study.project(*args,owned=bool(owned))
    audit = phase=="auditor"
    def save(key,value):
        data = encode(value)
        name = key+".json.gz"
        with (out/(phase+"_"+name)).open("xb") as f:
            f.write(gzip.compress(data,mtime=0))
        if audit:
            assert data==gzip.decompress((out/("producer_"+name)).read_bytes())
    save("eligibility",log)
    summaries = {}
    for v,panels in projected.items():
        summaries[v]={}
        for mode,rows in panels.items():
            def checkpoint(fold,val):
                save(v+"_"+mode+"_"+str(fold),val)
                if time.monotonic()-start>900:raise TimeoutError("15 minute phase cap")
            records=study.run(rows,folds,62 if v=="FG_FSG" else 26,audit,checkpoint)
            summaries[v][mode]=study.evaluate(records,2281000+study.parent.VIEWS.index(v)*2+study.PANELS.index(mode))
    write(out/(phase+"_summary.json"),summaries)
    digest = hashlib.sha256(encode(summaries)).hexdigest()
    if audit:
        assert (out/"producer_summary.json").read_bytes()==encode(summaries)
    write(out/(phase+"_receipt.json"),dict(freeze=freeze,sha256=digest,seconds=round(time.monotonic()-start,2)))
    print({v:{m:d["status"] for m,d in p.items()} for v,p in summaries.items()})


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=("producer","auditor"))
    parser.add_argument("--owned",choices=("adjacent","lexical"))
    parser.add_argument("--freeze",default="invented")
    a=parser.parse_args()
    run(a.phase,a.freeze,a.owned)
