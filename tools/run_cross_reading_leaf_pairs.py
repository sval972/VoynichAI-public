"""Guarded one-pass certification of physical-line matched sign-position decisions."""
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
from src.statistics import cross_reading_leaf_pairs as study
from tools.run_leaf_return_process import SOURCES,HASHES,write,encode,install_guard

SPEC = "experiments/E2291_CROSS_READING_LEAF_PAIRS.md"


def run(phase,freeze,owned):
    start = time.monotonic()
    if owned:
        base = ROOT/"results/preparation/20261123_cross_reading_leaf"/owned
        paths = [base/n for n in ("ledger.gz","profile.gz","split.json","metadata.gz","folds.json")]
        hashes = json.loads((base/"hashes.json").read_bytes())
        assert not set(hashes) & set(HASHES)
        out = base/"out"
    else:
        assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        modules = [SPEC, "src/statistics/cross_reading_leaf_pairs.py","tools/run_cross_reading_leaf_pairs.py","src/statistics/unanchored_reading_code.py","src/statistics/native_rewrite_transfer.py","src/statistics/page_edit_support.py", "tools/run_currier_position_information.py", "tools/run_leaf_return_process.py",
                   "src/statistics/currier_position_information.py","src/statistics/currier_key_ceiling.py","src/statistics/leaf_pairing.py",
                   "src/statistics/leaf_return_process.py","src/statistics/leaf_word_evaluation.py",
                   "src/statistics/leaf_word_generation.py","src/statistics/triple_rank_substitutions.py",
                   "tools/run_triple_rank_substitutions.py","tools/profile_cell_runner.py"]
        for name in modules:
            assert (ROOT/name).read_bytes()==subprocess.check_output(["git","show",freeze+":"+name])
        paths = [ROOT/p for p in (*SOURCES,"data/metadata/E005_development_folds.json")]
        hashes = (*HASHES,"a1dae35e7c85820d7b964ff8f682e4a269fcb52dc2ab833b34061bcfbb6ecf56")
        out = ROOT/"results/E2291"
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
    books,folds = study.reading.projection(*args[:3],args[4])
    audit = phase=="auditor"
    def save(key,value):
        data = encode(value)
        name = key+".json.gz"
        with (out/(phase+"_"+name)).open("xb") as f:
            f.write(gzip.compress(data,mtime=0))
        if audit:
            assert data==gzip.decompress((out/("producer_"+name)).read_bytes())
    summaries = {}
    for v in study.reading.VIEWS:
        strata,front,back = study.face_rosters(books,args[3],args[2],v,bool(owned))
        save(v+"_roster",[[key,gs] for key,gs in strata.items()])
        parts = {tag:[] for tag in study.PANELS}
        prev_band = None
        for j,(key,gs) in enumerate(strata.items()):
            if key[0]!=prev_band:
                predict,stocks = study.translator(books,v,key[0],audit)
                prev_band=key[0]
            for tag in study.PANELS:
                faces=study.distributions(gs,front,back,predict,stocks,tag)
                if len(faces)>=2:
                    part=study.stratum(faces,"E2291"+v+str(j)+tag,audit)
                    parts[tag].append(part)
                    save(v+"_"+str(j)+"_"+tag,part)
                else:
                    save(v+"_"+str(j)+"_"+tag,dict(status="INSUFFICIENT_FACES",included=sorted(faces),original=gs))
            if time.monotonic()-start>900:
                raise TimeoutError("fifteen minute phase cap")
        summaries[v]={tag:study.assess(ss) for tag,ss in parts.items()}
    write(out/(phase+"_summary.json"),summaries)
    digest = hashlib.sha256(encode(summaries)).hexdigest()
    if audit:
        assert (out/"producer_summary.json").read_bytes()==encode(summaries)
    write(out/(phase+"_receipt.json"),dict(freeze=freeze,sha256=digest,seconds=round(time.monotonic()-start,2)))
    print({v:{s:r["status"] for s,r in scores.items()} for v,scores in summaries.items()})


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=("producer","auditor"))
    parser.add_argument("--owned",choices=("paired","shared"))
    parser.add_argument("--freeze",default="invented")
    a=parser.parse_args()
    run(a.phase,a.freeze,a.owned)
