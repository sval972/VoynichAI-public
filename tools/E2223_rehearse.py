"""Bind complete source-free delivery before any native coupled-extent admission."""
from pathlib import Path
import shutil
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2223 as run
from tools import E2223_verify as verifier


def main():
    small = run.load(run.OUT+"/preparation/final_small/qualification.json")
    assert small["status"] == "PASS" and small["native_entrypoint_branches"] == ["producer","auditor"]
    prep = "results/preparation/20261119_coupled_extent"
    assert run.load(prep+"/math_qualification.json")["status"] == "PASS"
    assert run.load(prep+"/resource_decision.json")["revised_seconds"] == run.HARD_SECONDS
    assert max(row["conservative_full_seconds"] for row in run.load(prep+"/cost_forecast.json")["timings"].values()) < run.HARD_SECONDS
    paths = set()
    for module in list(sys.modules.values()):
        filename = getattr(module,"__file__",None)
        if filename:
            path = Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix == ".py":
                paths.add(path.relative_to(ROOT).as_posix())
    paths.update({run.PROTOCOL,"tools/E2223_rehearse.py","tools/E2223_qualify.py",
        "tools/qualify_coupled_extent.py","tools/benchmark_coupled_extent.py",
        "tools/coupled_extent_study.py","src/statistics/coupled_extent.py",
        "tools/qualify_coupled_extent_study.py","tools/qualify_coupled_extent_performance.py",
        "experiments/20261119_COUPLED_EXTENT_DECISION.md",
        "reports/E2223_MATH_AND_COST_READINESS.md"})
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
