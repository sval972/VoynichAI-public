"""Guarded work-style calibration from three known-Arabic training/development sources."""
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
from src.statistics import genre_line_calibration as study
from tools.profile_cell_runner import install_guard
from tools.run_triple_rank_substitutions import encode,write

SPEC="experiments/E2305_GENRE_LINE_CALIBRATION.md"
IDENTITIES="data/metadata/E2305_source_identities.json"
VIEWS=("FG_FSG","ZL_EVA","IT_EVA")
PREP="results/preparation/20261123_genre_line"
SOURCES={"MED":"results/E653/v1/SOURCE/all_word_projection_ledger.jsonl.gz",
         **{b:"results/E055/v1/Arabic_"+b+"_tokens.jsonl.gz" for b in ("GEN","EXO")},
         **{v:"results/E2303/producer_"+v+"_native_shapes.json.gz" for v in VIEWS}}
EXPECTED={"MED":363618,"GEN":21251,"EXO":17073}


def read_words(raw,name):
    types={}
    words=[]
    previous_end=0
    previous_span=-1
    seen=set()
    for line in gzip.GzipFile(fileobj=io.BytesIO(raw)):
        r=json.loads(line)
        if name=="MED":
            p=r["projection"]
            assert p["status"]=="ACCEPTED" and r["accepted_sequence_index"]==len(words)
            assert r["source_span_index"]>previous_span and p["source_start_byte"]>=previous_end
            assert p["source_end_byte"]>p["source_start_byte"] and p["projected_word"]==p["raw_text"]
            previous_span=r["source_span_index"]
            previous_end=p["source_end_byte"]
            ws=[p["projected_word"]]
        else:
            assert (r["candidate"],r["book"],r["role"])==("Arabic",name,"fit")
            assert r["verse_id"] not in seen
            seen.add(r["verse_id"])
            ws=[t["outputs"]["AR_LETTERS"] for t in r["tokens"] if t["eligible"] and t["outputs"]["AR_LETTERS"]]
            assert len(ws)==len(r["tokens"])
        words.extend(types.setdefault(w,len(types)) for w in ws)
    return words,dict(tokens=len(words),types=len(types),verses=len(seen) or None)


def run(phase,freeze,owned):
    if owned:
        base=ROOT/PREP/owned
        sources={k:(base/(k+".gz")).relative_to(ROOT).as_posix() for k in SOURCES}
        hashes=json.loads((base/"hashes.json").read_bytes())
        out=base/"out"
    else:
        assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        for n in (SPEC,IDENTITIES,"src/statistics/genre_line_calibration.py","tools/run_genre_line_calibration.py",
                  "src/statistics/position_key_power.py","tools/profile_cell_runner.py","tools/run_triple_rank_substitutions.py"):
            assert (ROOT/n).read_bytes()==subprocess.check_output(["git","show",freeze+":"+n])
        sources=SOURCES
        hashes=json.loads((ROOT/IDENTITIES).read_bytes())
        assert set(hashes)==set(sources.values())
        out=ROOT/"results/E2305"
    out.mkdir(exist_ok=True,parents=True)
    allowed=set()
    install_guard(SPEC,out,allowed,set())
    start=time.monotonic()
    audit=phase=="auditor"
    if audit:
        prior=json.loads((out/"producer_receipt.json").read_bytes())
        assert prior["freeze"]==freeze
    write(out/(phase+"_started.json"),dict(freeze=freeze))
    streams={}
    provenance={}
    shapes={}
    with (out/(phase+"_admissions.jsonl")).open("xb") as log:
        for name,path in sources.items():
            p=ROOT/path
            log.write(encode([path,hashes[path]])+b"\n")
            log.flush()
            allowed.add(p)
            try: raw=p.read_bytes()
            finally: allowed.remove(p)
            assert hashlib.sha256(raw).hexdigest()==hashes[path]
            if name in VIEWS:
                shapes[name]=json.loads(gzip.decompress(raw))
                if not owned:
                    assert len(shapes[name])==501
            else:
                streams[name],provenance[name]=read_words(raw,name)
                if not owned:
                    assert len(streams[name])==EXPECTED[name]
            del raw
    outcome={}
    for view in VIEWS:
        result=study.assess(shapes[view],streams,audit)
        path=view+".json"
        write(out/(phase+"_"+path),result)
        if audit:
            assert encode(result)==(out/("producer_"+path)).read_bytes()
        outcome[view]={m:x["decision"] for m,x in result["modes"].items()}
        if owned:
            assert all(x["work_recognizable"]==(owned=="distinct") for x in outcome[view].values())
        if time.monotonic()-start>600:
            raise TimeoutError("ten-minute phase cap")
    result=dict(provenance=provenance,outcome=outcome)
    write(out/(phase+"_summary.json"),result)
    digest=hashlib.sha256(encode(result)).hexdigest()
    if audit:
        assert prior["sha256"]==digest and encode(result)==(out/"producer_summary.json").read_bytes()
    write(out/(phase+"_receipt.json"),dict(freeze=freeze,sha256=digest,seconds=round(time.monotonic()-start,2)))
    print({v:{m:r["work_recognizable"] for m,r in modes.items()} for v,modes in outcome.items()})


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=("producer","auditor"))
    parser.add_argument("--freeze",default="invented")
    parser.add_argument("--owned",choices=("distinct","same"))
    args=parser.parse_args()
    run(args.phase,args.freeze,args.owned)
