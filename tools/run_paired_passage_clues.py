"""Scoped FIT-only intake for known-answer passage correspondence."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.profile_cell_runner import install_guard
from tools.run_triple_rank_substitutions import write,encode
from src.statistics import paired_passage_clues as study

SPEC="experiments/E2330_PAIRED_PASSAGE_CLUES.md"
IDENTITIES="data/metadata/E2306_source_identities.json"


def run(phase,freeze):
    assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
    for name in (SPEC,IDENTITIES,"tools/run_paired_passage_clues.py","src/statistics/paired_passage_clues.py",
                 "tools/profile_cell_runner.py","tools/run_triple_rank_substitutions.py"):
        assert (ROOT/name).read_bytes()==subprocess.check_output(["git","show",freeze+":"+name])
    hashes=json.loads((ROOT/IDENTITIES).read_bytes())
    out=ROOT/"results/E2330"
    out.mkdir(exist_ok=True)
    allowed=set()
    install_guard(SPEC,out,allowed,set())
    assert not list(out.glob("*failure.json"))
    audit=phase=="auditor"
    if audit:
        parent=json.loads((out/"producer_receipt.json").read_bytes())
        assert parent["freeze"]==freeze
    start=time.monotonic()
    write(out/(phase+"_started.json"),dict(freeze=freeze))
    books={}
    provenance={}
    summaries={}
    try:
        with (out/(phase+"_admissions.jsonl")).open("xb") as log:
            for book in ("GEN","EXO"):
                books[book]={}
                for lang,view in (("Latin","LA_EXPANDED"),("Arabic","AR_LETTERS")):
                    name=f"results/E055/v1/{lang}_{book}_tokens.jsonl.gz"
                    path=ROOT/name
                    log.write(encode([name,hashes[name],"E055_FIT"])+b"\n")
                    log.flush()
                    allowed.add(path)
                    try:raw=path.read_bytes()
                    finally:allowed.remove(path)
                    assert hashlib.sha256(raw).hexdigest()==hashes[name]
                    verses={}
                    original=0
                    for row in map(json.loads,gzip.decompress(raw).splitlines()):
                        assert (row["candidate"],row["book"],row["role"])==(lang,book,"fit")
                        k=row["verse_id"]
                        assert k not in verses
                        original+=len(row["tokens"])
                        verses[k]=[t["outputs"][view] for t in row["tokens"] if t["eligible"] and t["outputs"][view]]
                    books[book][lang]=verses
                    provenance[book+lang]=dict(original=original,eligible=sum(map(len,verses.values())),verses=len(verses),
                        identity_sha256=hashlib.sha256(encode(sorted(verses))).hexdigest())
        active=study.complete(books)
        for idx,(label,test) in enumerate((("GEN","EXO"),("EXO","GEN"))):
            for li,lang in enumerate(study.LANGS):
                for n in (12,96):
                    key=f"{label}_{test}_{lang}_{n}"
                    summary,detail=study.evaluate(active[label],active[test],lang,n,audit,233000+idx*200+li*100+n)
                    write(out/(phase+"_"+key+".json"),detail)
                    if audit: assert (out/("producer_"+key+".json")).read_bytes()==encode(detail)
                    summaries[key]=summary
                    assert time.monotonic()-start<300
        result=dict(coverage=provenance,retained={b:len(rows) for b,rows in active.items()},panels=summaries)
        write(out/(phase+"_summary.json"),result)
        digest=hashlib.sha256(encode(result)).hexdigest()
        if audit:assert parent["sha256"]==digest
        write(out/(phase+"_receipt.json"),dict(sha256=digest,freeze=freeze,seconds=time.monotonic()-start))
        print({key:v["accuracy"] for key,v in summaries.items()})
    except BaseException as exc:
        write(out/(phase+"_failure.json"),dict(kind=type(exc).__name__))
        raise


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=("producer","auditor"))
    p.add_argument("--freeze",required=True)
    a=p.parse_args()
    run(a.phase,a.freeze)
