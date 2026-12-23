"""Admit each frozen training derivative once and seal the line-pair counts."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import alternating_line_shapes as study
from tools.run_triple_rank_substitutions import SOURCES, HASHES, encode, write, install_guard

SPEC = "experiments/E2348_ALTERNATING_LINE_SHAPES.md"


def run(phase, freeze):
    start = time.monotonic()
    for path in (SPEC, "src/statistics/alternating_line_shapes.py", "tools/run_alternating_line_shapes.py",
                 "tools/E1182.py", "tools/run_triple_rank_substitutions.py",
                 "src/statistics/triple_rank_substitutions.py", "tools/profile_cell_runner.py"):
        assert (ROOT/path).read_bytes() == subprocess.check_output(["git", "show", freeze + ":" + path])
    out = ROOT / "results/E2348"
    out.mkdir(exist_ok=True)
    allowed = set()
    install_guard(SPEC, out, allowed, set())
    write(out / (phase + "_started.json"), dict(freeze=freeze))
    inputs = []
    with (out / (phase + "_admissions.jsonl")).open("xb") as journal:
        for i, (source, digest) in enumerate(zip(SOURCES, HASHES, strict=True)):
            path = ROOT / source
            journal.write(encode([source, digest]) + b"\n")
            journal.flush()
            allowed.add(path)
            try:
                raw = path.read_bytes()
            finally:
                allowed.remove(path)
            if i == 0:
                raw = gzip.decompress(raw)
            assert hashlib.sha256(raw).hexdigest() == digest
            inputs.append(json.loads(gzip.decompress(raw) if i == 1 else raw))
    audit = phase == "auditor"
    books = study.records(*inputs, audit)
    results = {}
    for view, (lines, counts) in books.items():
        result = dict(projection=counts, gaps={})
        for gap in (1, 2):
            groups, pairs = study.inventory(lines, gap, audit)
            ledger = {g: dict(pairs=pairs[g], events=[[orbit, slot, n] for (orbit, slot), n in sorted(rows.items())])
                      for g, rows in sorted(groups.items())}
            name = f"_{view}_{gap}.json.gz"
            data = encode(ledger)
            with (out / (phase + name)).open("xb") as f:
                f.write(gzip.compress(data, mtime=0))
            if audit:
                assert gzip.decompress((out / ("producer" + name)).read_bytes()) == data
            result["gaps"][gap] = study.summarize(groups, pairs)
            if time.monotonic() - start > 300:
                raise TimeoutError("phase cap")
        results[view] = result
    write(out / (phase + "_summary.json"), results)
    if audit:
        assert encode(results) == (out / "producer_summary.json").read_bytes()
    write(out / (phase + "_receipt.json"), dict(freeze=freeze, sha256=hashlib.sha256(encode(results)).hexdigest(),
                                                seconds=round(time.monotonic()-start, 2)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["producer", "auditor"])
    parser.add_argument("freeze")
    args = parser.parse_args()
    run(args.phase, args.freeze)
