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
from src.statistics import anonymous_language_controls as study
from src.statistics.phrase_code_exceptions import historical
from src.corpus.control_views import normalize

SPEC="experiments/E2306_ANONYMOUS_LANGUAGE_CONTROLS.md"
IDENTITIES="data/metadata/E2306_source_identities.json"
PREP="results/preparation/20261123_anonymous_language"
SOURCES={"LAYOUT":"results/E2303/producer_geometry.json.gz",
         **{l+"_"+b:"results/E055/v1/"+l+"_"+b+"_tokens.jsonl.gz" for l in study.LANGS for b in study.BOOKS},
         "MED":"results/E653/v1/SOURCE/all_word_projection_ledger.jsonl.gz",
         "ITTB":"results/preparation/20261123_ittb/train2/body.bin",
         "GOTHIC":"results/preparation/20261123_gothic_dictionary/train2/body.bin"}


def project(raw,name,owned):
    if name=="MED" or name.startswith("Arabic_"):
        return read_words(raw,name.split("_")[-1])
    if name.startswith("Latin_"):
        forms=[]
        ids=set()
        for line in gzip.GzipFile(fileobj=io.BytesIO(raw)):
            row=json.loads(line)
            assert (row["candidate"],row["role"],row["book"])==("Latin","fit",name.split("_")[1])
            assert row["verse_id"] not in ids
            ids.add(row["verse_id"])
            forms.extend(t["outputs"]["LA_EXPANDED"] for t in row["tokens"] if t["eligible"] and t["outputs"]["LA_EXPANDED"])
        return forms,dict(tokens=len(forms),verses=len(ids))
    lang="Latin" if name=="ITTB" else "Gothic"
    tokens,meta=historical(raw,lang,owned)
    forms=[]
    skipped=0
    for t in tokens:
        if name=="ITTB":
            try:
                w=normalize(t.word,"Latin")["LA_EXPANDED"]
            except ValueError:
                skipped+=1
                continue
        else:
            w=t.word
        forms.append(w)
    return forms,dict(upstream=meta,tokens=len(forms),unsupported_in_latin_view=skipped)


def run(phase,freeze,owned):
    if owned:
        base=ROOT/PREP/owned
        paths={n:(base/(n+".bin")).relative_to(ROOT).as_posix() for n in SOURCES}
        hashes=json.loads((base/"hashes.json").read_bytes())
        out=base/"out"
    else:
        assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
        for n in (SPEC,IDENTITIES,"src/statistics/anonymous_language_controls.py","tools/run_anonymous_language_controls.py",
                  "tools/run_genre_line_calibration.py","src/statistics/genre_line_calibration.py","src/statistics/phrase_code_exceptions.py",
                  "src/statistics/lemma_control.py","src/statistics/position_key_power.py","src/corpus/control_views.py","tools/profile_cell_runner.py"):
            assert (ROOT/n).read_bytes()==subprocess.check_output(["git","show",freeze+":"+n])
        hashes=json.loads((ROOT/IDENTITIES).read_bytes())
        paths=SOURCES
        assert set(paths.values())==set(hashes)
        out=ROOT/"results/E2306"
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
            if name=="LAYOUT":
                geometry=json.loads(gzip.decompress(raw))
                lengths=[n for _,n in geometry['IT_EVA']]
                if not owned:assert (len(lengths),sum(lengths))==(501,4216)
            else:
                streams[name],provenance[name]=project(raw,name,bool(owned))
            del raw
    answer=study.assess(lengths,streams,audit)
    answer["provenance"]=provenance
    if owned:assert all(x["assessment"]["passes"]==(owned=="distinct") for x in answer["results"].values())
    assert time.monotonic()-started<600
    write(out/(phase+"_summary.json"),answer)
    digest=hashlib.sha256(encode(answer)).hexdigest()
    if audit:assert parent["sha256"]==digest and encode(answer)==(out/"producer_summary.json").read_bytes()
    write(out/(phase+"_receipt.json"),dict(freeze=freeze,sha256=digest,seconds=round(time.monotonic()-started,2)))
    print({k:r["assessment"]["passes"] for k,r in answer["results"].items()})


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=("producer","auditor"))
    parser.add_argument("--owned",choices=("same","distinct"))
    parser.add_argument("--freeze",default="invented")
    args=parser.parse_args()
    run(args.phase,args.freeze,args.owned)
