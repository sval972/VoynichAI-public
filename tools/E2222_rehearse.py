"""Bind complete source-free delivery before any native frequency admission."""
from pathlib import Path
import shutil
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2222 as run
from tools import E2222_verify as verifier


def main():
    small = run.load(run.OUT+"/preparation/final_small/qualification.json")
    assert small["status"] == "PASS" and small["native_entrypoint_branches"] == ["producer","auditor"]
    prep = "results/preparation/20261119_fitting_frequency"
    assert run.load(prep+"/math_qualification.json")["status"] == "PASS"
    assert run.load(prep+"/cost_forecast.json")["status"] == "ADMIT_COST"
    paths = set()
    for module in list(sys.modules.values()):
        filename = getattr(module,"__file__",None)
        if filename:
            path = Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix == ".py":
                paths.add(path.relative_to(ROOT).as_posix())
    paths.update({run.PROTOCOL,"tools/E2222_rehearse.py","tools/E2222_qualify.py",
        "tools/qualify_fitting_frequency.py","tools/benchmark_fitting_frequency.py",
        "experiments/20261119_FITTING_FREQUENCY_DECISION.md",
        "reports/E2222_MATH_AND_COST_READINESS.md"})
    for folder in (prep,run.OUT+"/preparation"):
        paths.update(path.relative_to(ROOT).as_posix()
                     for path in (ROOT/folder).rglob("*") if path.is_file())
    bindings = {path:run.files.digest(ROOT/path) for path in sorted(paths)}
    run.write(run.OUT+"/preparation/full_rehearsal_bindings.json",
              dict(bindings=bindings,actual_payload_reads=0,protected_payload_reads=0))
    directory = run.OUT+"/owned/"+str(time.time_ns())
    run.write(directory+"/started.json",dict(actual_payload_reads=0,protected_payload_reads=0))
    path = directory+"/invented_prior_result.json.gz"
    shutil.copyfile(ROOT/run.OWNED_SOURCE,ROOT/path)
    layout = run.load(run.OWNED_LAYOUT)
    run.write(directory+"/invented_layout.json",layout)
    p = run.run_once(path,run.OWNED_SHA,layout["split"],layout["folds"],directory,False,"0"*40,True)
    a = run.run_once(path,run.OWNED_SHA,layout["split"],layout["folds"],directory,True,"0"*40,True)
    run.write(directory+"/qualification.json",dict(status="PASS",producer=p,auditor=a,
              actual_payload_reads=0,protected_payload_reads=0))
    verifier.verify(directory,True)
    assert all(run.files.digest(ROOT/path) == expected for path,expected in bindings.items())
    print(directory)


if __name__ == "__main__":
    main()
