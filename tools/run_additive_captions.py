"""Frozen analysis of additive sign values on eligible TRAIN calendar captions."""
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics import additive_caption_keys as study
from src.statistics.calendar_caption_inventory import captions
from tools.run_positional_captions import FILES
from tools.run_leaf_return_process import encode, install_guard, write

SPEC = "experiments/E2339_ADDITIVE_CAPTION_KEYS.md"


def run(phase, freeze):
    assert phase in ("producer","auditor")
    audit = phase == "auditor"
    start = time.monotonic()
    assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip() == freeze
    for name in (SPEC, "src/statistics/additive_caption_keys.py", "tools/run_additive_captions.py",
                 "src/statistics/calendar_caption_inventory.py", "src/corpus/train_label_prose.py",
                 "tools/run_positional_captions.py", "tools/profile_cell_runner.py"):
        assert (ROOT/name).read_bytes() == subprocess.check_output(["git","show",freeze+":"+name])
    out = ROOT / "results/E2339"
    out.mkdir(parents=True, exist_ok=True)
    allowed = set()
    install_guard(SPEC, out, allowed, set())
    write(out/(phase+"_start.json"),dict(freeze=freeze))
    buffers = []
    with (out/(phase+"_admissions.jsonl")).open("xb") as log:
        for name, digest in FILES:
            path = ROOT/name
            log.write(encode([name,digest])+b"\n")
            log.flush()
            allowed.add(path)
            try:
                raw = path.read_bytes()
            finally:
                allowed.remove(path)
            assert hashlib.sha256(raw).hexdigest() == digest
            buffers.append(raw)
    source = [json.loads(s) for s in gzip.decompress(buffers[0]).splitlines()]
    assert len(source) == 5464
    views = captions(source, json.loads(buffers[1]))
    results = {}
    for view in ("AGREE","ZL","IT"):
        rows = study.make_rows(views[view])
        result = study.assess(rows, audit, view=="AGREE")
        results[view] = result
        write(out/(phase+"_"+view+".json"),result)
        if audit:
            assert (out/("producer_"+view+".json")).read_bytes() == encode(result)
        print(view, len(rows), result["floors"], result["best"]["misses"], flush=True)
        if time.monotonic()-start > 300:
            raise TimeoutError("five minute phase cap at view boundary")
    write(out/(phase+"_receipt.json"),dict(freeze=freeze, seconds=round(time.monotonic()-start,1),
          sha256=hashlib.sha256(encode(results)).hexdigest()))


if __name__ == "__main__":
    run(*sys.argv[1:])
