"""Guarded one-pass certification of optimal positional sign renamings."""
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
from src.statistics import currier_key_ceiling as study
from tools.run_leaf_return_process import SOURCES,HASHES,write,encode,install_guard

SPEC = "experiments/E2278_CURRIER_KEY_CEILING.md"


def run(phase,freeze,owned):
    start = time.monotonic()
    if owned:
        base = ROOT/"results/preparation/20261123_currier_keys"/owned
        paths = [base/n for n in ("ledger.gz","profile.gz","split.json","metadata.gz")]
        hashes = json.loads((base/"hashes.json").read_bytes())
        assert not set(hashes) & set(HASHES)
        out = base/"out"
    else:
        assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        modules = [SPEC, "tools/run_currier_key_ceiling.py", "tools/run_leaf_return_process.py",
                   "src/statistics/currier_key_ceiling.py","src/statistics/leaf_pairing.py",
                   "src/statistics/leaf_return_process.py","src/statistics/leaf_word_evaluation.py",
                   "src/statistics/leaf_word_generation.py","src/statistics/triple_rank_substitutions.py",
                   "tools/run_triple_rank_substitutions.py","tools/profile_cell_runner.py"]
        for name in modules:
            assert (ROOT/name).read_bytes()==subprocess.check_output(["git","show",freeze+":"+name])
        paths = [ROOT/p for p in SOURCES]
        hashes = HASHES
        out = ROOT/"results/E2278"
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
    projected,log = study.projection(*args,owned=bool(owned))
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
    for v,(alphabet,panels) in projected.items():
        summaries[v]={}
        for mode,rows in panels.items():
            def checkpoint(g,val):
                save(v+"_"+mode+"_"+g,val)
                if time.monotonic()-start>900:raise TimeoutError("15 minute phase cap")
            scores=study.solve(rows,alphabet,audit,checkpoint)
            summaries[v][mode]={style:study.evaluate(gs,2278100+50*study.parent.VIEWS.index(v)+2*study.PANELS.index(mode)+int(style=="B"))
                                for style,gs in scores.items()}
    write(out/(phase+"_summary.json"),summaries)
    digest = hashlib.sha256(encode(summaries)).hexdigest()
    if audit:
        assert (out/"producer_summary.json").read_bytes()==encode(summaries)
    write(out/(phase+"_receipt.json"),dict(freeze=freeze,sha256=digest,seconds=round(time.monotonic()-start,2)))
    print({v:{m:[s["status"] for s in d.values()] for m,d in p.items()} for v,p in summaries.items()})


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=("producer","auditor"))
    parser.add_argument("--owned",choices=("common","conflicting"))
    parser.add_argument("--freeze",default="invented")
    a=parser.parse_args()
    run(a.phase,a.freeze,a.owned)
