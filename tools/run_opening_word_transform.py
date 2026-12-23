"""Frozen two-pass check of added and overwritten opening signs against a distinct word stock."""
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics.opening_word_transform import measure
from tools.run_positional_captions import FILES
from tools.run_leaf_return_process import install_guard, write, encode

SPEC = "experiments/E2357_OPENING_WORD_TRANSFORM.md"


def run(phase, freeze):
    assert phase in ("producer", "auditor")
    assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==freeze
    for name in (SPEC, "tools/run_opening_word_transform.py", "src/statistics/marked_opener_returns.py", "src/statistics/opening_word_transform.py","src/statistics/marked_line_parity.py",
                 "src/statistics/page_turn_repetition.py", "tools/run_positional_captions.py",
                 "tools/profile_cell_runner.py", "tools/run_leaf_return_process.py",
                 "src/corpus/ivtff.py", "src/corpus/train_label_prose.py"):
        frozen = subprocess.check_output(["git","show",freeze+":"+name])
        assert frozen.replace(b"\r\n",b"\n")== (ROOT/name).read_bytes().replace(b"\r\n",b"\n")
    out = ROOT/"results/E2357"
    out.mkdir(parents=True,exist_ok=True)
    allowed = set()
    install_guard(SPEC, out, allowed, set())
    write(out/(phase+"_start.json"),dict(freeze=freeze))
    payloads = []
    with (out/(phase+"_admissions.jsonl")).open("xb") as log:
        for filename,digest in FILES:
            path = ROOT/filename
            log.write(encode([filename,digest])+b"\n")
            log.flush()
            allowed.add(path)
            try:
                raw = path.read_bytes()
            finally:
                allowed.remove(path)
            assert hashlib.sha256(raw).hexdigest()==digest
            payloads.append(raw)
    rows = [json.loads(line) for line in gzip.decompress(payloads[0]).splitlines()]
    assert len(rows)==5464
    result = measure(rows,json.loads(payloads[1]),phase=="auditor")
    for key, value in result.items():
        write(out/(phase+"_"+key+".json"),value)
        if phase=="auditor":
            assert encode(value)==(out/("producer_"+key+".json")).read_bytes()
    write(out/(phase+"_receipt.json"), dict(freeze=freeze,sha256=hashlib.sha256(encode(result)).hexdigest()))
    print({v:(r["n"],r["groups"],r["addition_favored"],r["overwritten_or_unchanged_favored"],r["stock_beats_both"]) for v,r in result["summary"].items()})


if __name__=="__main__":
    run(*sys.argv[1:])
