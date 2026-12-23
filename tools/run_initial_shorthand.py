"""Guarded development-only known-answer calibration on seven attributed sources."""
import argparse
import gzip
import hashlib
import io
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import initial_shorthand as study
from tools.run_anonymous_language_controls import SOURCES, IDENTITIES, project, install_guard, write, encode

SPEC = "experiments/E2349_INITIAL_SHORTHAND.md"
FIT = ("Arabic_GEN", "Arabic_EXO", "Latin_GEN", "Latin_EXO")
CHALLENGE = ("ITTB", "MED", "GOTHIC")


def word_stream(raw, name):
    if name != "MED" and not name.startswith("Arabic_"):
        return project(raw, name, False)
    words = []
    verses = set()
    previous_end, previous_span = 0, -1
    for line in gzip.GzipFile(fileobj=io.BytesIO(raw)):
        row = json.loads(line)
        if name == "MED":
            p = row["projection"]
            assert p["status"] == "ACCEPTED" and row["accepted_sequence_index"] == len(words)
            assert p["source_start_byte"] >= previous_end and p["source_end_byte"] > p["source_start_byte"]
            assert row["source_span_index"] > previous_span and p["projected_word"] == p["raw_text"]
            previous_end, previous_span = p["source_end_byte"], row["source_span_index"]
            words.append(p["projected_word"])
        else:
            assert (row["candidate"], row["role"], row["book"]) == ("Arabic", "fit", name.split("_")[1])
            assert row["verse_id"] not in verses
            verses.add(row["verse_id"])
            for token in row["tokens"]:
                assert token["eligible"] and token["outputs"]["AR_LETTERS"]
                words.append(token["outputs"]["AR_LETTERS"])
    return words, dict(tokens=len(words), verses=len(verses) or None)


def run(phase, freeze):
    for path in (SPEC, IDENTITIES, "tools/run_initial_shorthand.py", "src/statistics/initial_shorthand.py",
                 "tools/run_anonymous_language_controls.py", "src/statistics/phrase_code_exceptions.py",
                 "src/statistics/ending_agreement.py", "src/corpus/control_views.py",
                 "tools/run_triple_rank_substitutions.py", "tools/profile_cell_runner.py"):
        assert (ROOT/path).read_bytes() == subprocess.check_output(["git","show",freeze+":"+path])
    hashes = json.loads((ROOT/IDENTITIES).read_bytes())
    out = ROOT / "results/E2349"
    out.mkdir(exist_ok=True)
    allowed = set()
    install_guard(SPEC, out, allowed, set())
    start = time.monotonic()
    write(out/(phase+"_started.json"), dict(freeze=freeze))
    by_source = {}
    audit = phase == "auditor"
    with (out/(phase+"_admissions.jsonl")).open("xb") as journal:
        for name in (*FIT, *CHALLENGE):
            path = SOURCES[name]
            journal.write(encode([name,path,hashes[path]])+b"\n")
            journal.flush()
            allowed.add(ROOT/path)
            try:
                raw = (ROOT/path).read_bytes()
            finally:
                allowed.remove(ROOT/path)
            assert hashlib.sha256(raw).hexdigest() == hashes[path]
            words, provenance = word_stream(raw, name)
            chunks = study.sample(words, audit)
            record = dict(chunks=chunks, provenance=provenance)
            suffix = "_" + name + ".json"
            write(out/(phase+suffix), record)
            if audit:
                assert (out/("producer"+suffix)).read_bytes() == encode(record)
            by_source[name] = chunks
            del raw, words
            if time.monotonic() - start > 600:
                raise TimeoutError("phase cap")
    result = study.assess(by_source, FIT, CHALLENGE)
    write(out/(phase+"_summary.json"), result)
    if audit:
        assert encode(result) == (out/"producer_summary.json").read_bytes()
    write(out/(phase+"_receipt.json"), dict(freeze=freeze, seconds=round(time.monotonic()-start,2),
                                            sha256=hashlib.sha256(encode(result)).hexdigest()))


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=("producer","auditor"))
    parser.add_argument("freeze")
    a=parser.parse_args()
    run(a.phase,a.freeze)
