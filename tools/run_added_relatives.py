"""Frozen count-only runner. Execute phases separately and preserve original failures."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import added_relatives as science
from tools.prepare_unit_edit_reference import working_set
from tools.profile_cell_runner import install_guard, compare, resolved

SOURCE = "results/E2242/group_cohort_counts.tsv.gz"
SOURCE_SHA = "ee813c272e86961fd704140d8509a04c7d735791b13ff8e14c9d52e546dad775"


def save(path, value):
    with path.open("x",encoding="utf8") as stream:
        json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False)
        stream.write("\n")


def execute(phase,spec_path,freeze):
    start = time.monotonic()
    spec_file = resolved(spec_path)
    spec_bytes = spec_file.read_bytes()
    spec = json.loads(spec_bytes)
    assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip() == freeze
    assert subprocess.check_output(["git","show",freeze+":"+spec_path]) == spec_bytes
    owned = spec["role"] == "INVENTED_COUNT_TABLE"
    if owned:
        base = resolved(spec["out"])
        assert base.is_relative_to(ROOT/"results/preparation/20261123_added_relatives")
        assert resolved(spec["source"]).parent == base and spec["sha256"] != SOURCE_SHA
    else:
        assert spec["role"] == "DERIVED_TRAIN_COUNTS" and spec["source"] == SOURCE and spec["sha256"] == SOURCE_SHA
        assert spec["out"] == "results/E2243"
        base = resolved(spec["out"])
    allowed,hashes = set(),set()
    install_guard(spec_path,base,allowed,hashes)
    for name,digest in spec["bindings"].items():
        integrity = resolved(name)
        hashes.add(integrity)
        assert hashlib.sha256(integrity.read_bytes()).hexdigest() == digest,name
        hashes.remove(integrity)
    assert not any(base.glob("*failure.json"))
    previous = {"audit":"producer","verify":"audit"}.get(phase)
    if previous:
        prior = json.loads((base/(previous+"_receipt.json")).read_bytes())
        assert prior["status"] == "PASS" and prior["freeze"] == freeze
    save(base/(phase+"_start.json"),dict(phase=phase,freeze=freeze,pid=os.getpid()))
    reads = 0
    try:
        if phase == "verify":
            saved = json.loads((base/"producer_output.json").read_bytes())
            assert all(r["broad_residual_numerator"] == r["typed_residual_numerator"]+r["added_residual_numerator"]
                       for models in saved["groups"].values() for groups in models.values() for r in groups.values())
            result = science.assess(saved["groups"],audit=True)
            delta = compare(saved["assessment"],result)
        else:
            src = resolved(spec["source"])
            save(base/(phase+"_source_read.json"),dict(path=spec["source"],sha256=spec["sha256"],role=spec["role"]))
            allowed.add(src)
            reads += 1
            raw = src.read_bytes()
            allowed.remove(src)
            assert hashlib.sha256(raw).hexdigest() == spec["sha256"]
            groups = science.ledger(raw,audit=phase=="audit")
            result = science.assess(groups,audit=phase=="audit")
            package = dict(groups=groups,assessment=result)
            save(base/(phase+"_output.json"),package)
            delta = compare(json.loads((base/"producer_output.json").read_bytes()),package) if phase=="audit" else None
        elapsed = time.monotonic()-start
        memory = working_set()
        assert elapsed < 120 and memory < 512*1024**2
        assert sum(p.stat().st_size for p in base.iterdir() if p.is_file()) < 64*1024**2
        receipt = dict(status="PASS",freeze=freeze,source_reads=reads,protected_reads=0,
                       seconds=elapsed,sampled_memory_bytes=memory,delta=delta,outcome=result[science.MODELS[-1]]["status"])
        save(base/(phase+"_receipt.json"),receipt)
        print(json.dumps(receipt))
    except BaseException as error:
        save(base/(phase+"_failure.json"),dict(type=type(error).__name__,detail=str(error),source_reads=reads))
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase",choices=("producer","audit","verify"))
    parser.add_argument("--spec",required=True)
    parser.add_argument("--freeze",required=True)
    args = parser.parse_args()
    execute(args.phase,args.spec,args.freeze)
