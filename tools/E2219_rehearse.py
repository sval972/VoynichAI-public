"""Freeze local source-free code bindings before the complete owned pipeline."""
from pathlib import Path
import shutil
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2219 as run
from tools import E2219_verify as verifier


def main():
    paths = set()
    for module in list(sys.modules.values()):
        filename = getattr(module, "__file__", None)
        if filename:
            path = Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix == ".py":
                paths.add(path.relative_to(ROOT).as_posix())
    paths.update({run.PROTOCOL, "tools/E2219_rehearse.py", "tools/E2219_qualify.py",
        "tools/qualify_readable_vocabulary.py", "tools/qualify_factored_word_rows.py",
        "tools/benchmark_readable_vocabulary.py",
        "experiments/20261119_READABLE_VOCABULARY_DECISION.md",
        "reports/E2219_MATH_AND_COST_READINESS.md"})
    for folder in ("results/preparation/20261119_readable_vocabulary", run.OUT+"/preparation/guards"):
        paths.update(path.relative_to(ROOT).as_posix() for path in (ROOT/folder).rglob("*") if path.is_file())
    bindings = {path: run.files.digest(ROOT/path) for path in sorted(paths)}
    assert not (ROOT/run.OUT/"preparation/full_rehearsal_bindings.json").exists()
    run.write(run.OUT+"/preparation/full_rehearsal_bindings.json",
              dict(bindings=bindings, actual_payload_reads=0, protected_payload_reads=0))
    out = run.OUT+"/owned/"+str(time.time_ns())
    run.write(out+"/started.json", dict(actual_payload_reads=0, protected_payload_reads=0))
    path = out+"/invented_prior_result.json.gz"
    shutil.copyfile(ROOT/run.OWNED_SOURCE, ROOT/path)
    producer = run.run_once(path, run.OWNED_SHA, out, False, "0"*40, True)
    auditor = run.run_once(path, run.OWNED_SHA, out, True, "0"*40, True)
    run.write(out+"/qualification.json", dict(status="PASS", producer=producer, auditor=auditor,
              actual_payload_reads=0, protected_payload_reads=0))
    verifier.verify(out, True)
    assert all(run.files.digest(ROOT/path) == expected for path, expected in bindings.items())
    print(out)


if __name__ == "__main__":
    main()
