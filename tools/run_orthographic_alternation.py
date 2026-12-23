"""Known-answer work changes and absent-language challenges; length-only manuscript input."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.run_genre_line_calibration import read_words,install_guard,encode,write
from tools.run_anonymous_language_controls import project
from src.statistics import orthographic_alternation as study

SPEC="experiments/E2318_ORTHOGRAPHIC_ALTERNATION.md"
IDENTITIES="data/metadata/E2318_source_identities.json"
PREP="results/preparation/20261123_orthographic_alternation_v2"
SOURCES={"Latin_GEN":"results/E055/v1/Latin_GEN_tokens.jsonl.gz",
         "Latin_EXO":"results/E055/v1/Latin_EXO_tokens.jsonl.gz",
         "ITTB":"results/preparation/20261123_ittb/train2/body.bin"}


def run(phase,freeze,owned):
    if owned:
        base=ROOT/PREP/owned
        paths={n:(base/(n+".bin")).relative_to(ROOT).as_posix() for n in SOURCES}
        hashes=json.loads((base/"hashes.json").read_bytes())
        out=base/"out"
    else:
        assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        for n in (SPEC,IDENTITIES,"src/statistics/orthographic_alternation.py","tools/run_orthographic_alternation.py",
                  "src/statistics/anonymous_language_controls.py","tools/run_anonymous_language_controls.py",
                  "tools/run_genre_line_calibration.py","src/statistics/genre_line_calibration.py","src/statistics/phrase_code_exceptions.py",
                  "src/statistics/lemma_control.py","src/statistics/position_key_power.py","src/corpus/control_views.py","tools/profile_cell_runner.py"):
            assert (ROOT/n).read_bytes()==subprocess.check_output(["git","show",freeze+":"+n])
        hashes=json.loads((ROOT/IDENTITIES).read_bytes())
        paths=SOURCES
        assert set(paths.values())==set(hashes)
        out=ROOT/"results/E2318"
    out.mkdir(exist_ok=True,parents=True)
    allowed=set()
    install_guard(SPEC,out,allowed,set())
    started=time.monotonic()
    audit=phase=="auditor"
    if audit:
        parent=json.loads((out/"producer_receipt.json").read_bytes())
        assert parent["freeze"]==freeze
    write(out/(phase+"_started.json"),dict(freeze=freeze))
    streams={}
    provenance={}
    with (out/(phase+"_admissions.jsonl")).open("xb") as log:
        for name,path in paths.items():
            p=ROOT/path
            log.write(encode([name,path,hashes[path]])+b"\n")
            log.flush()
            allowed.add(p)
            try:raw=p.read_bytes()
            finally:allowed.remove(p)
            assert hashlib.sha256(raw).hexdigest()==hashes[path]
            streams[name],provenance[name]=project(raw,name,bool(owned))
            del raw
    books={}
    for name,words in streams.items():
        books[name]=study.chunks(words,audit,limit=3 if owned else 8)
        write(out/(phase+"_"+name+".json"),books[name])
        if audit:
            assert (out/("producer_"+name+".json")).read_bytes()==encode(books[name])
    answer=study.decision(books)
    assert time.monotonic()-started<600
    write(out/(phase+"_projection.json"),provenance)
    write(out/(phase+"_summary.json"),answer)
    digest=hashlib.sha256(encode(answer)).hexdigest()
    if audit:assert parent["sha256"]==digest and encode(answer)==(out/"producer_summary.json").read_bytes()
    write(out/(phase+"_receipt.json"),dict(freeze=freeze,sha256=digest,seconds=round(time.monotonic()-started,2)))
    print({k:r["passed"] for k,r in answer.items()})


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=("producer","auditor"))
    parser.add_argument("--owned",choices=("artificial",))
    parser.add_argument("--freeze",default="invented")
    args=parser.parse_args()
    run(args.phase,args.freeze,args.owned)
