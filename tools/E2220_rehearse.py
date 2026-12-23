"""Freeze complete source-free code bindings before full owned delivery."""
from pathlib import Path
import shutil
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2220 as run
from tools import E2220_verify as verifier


def main():
    assert run.load(run.OUT+"/preparation/final_small/qualification.json")["status"]=="PASS"
    assert run.load(run.OUT+"/preparation/independent_small.json")["status"]=="PASS"
    paths=set()
    for module in list(sys.modules.values()):
        filename=getattr(module,"__file__",None)
        if filename:
            path=Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix==".py":
                paths.add(path.relative_to(ROOT).as_posix())
    paths.update({run.PROTOCOL,"tools/E2220_rehearse.py","tools/E2220_qualify.py",
        "tools/E2220_verify_qualify.py","tools/qualify_vocabulary_tilt.py",
        "tools/benchmark_vocabulary_calibration.py",
        "experiments/20261119_VOCABULARY_CALIBRATION_DECISION.md",
        "reports/E2220_MATH_AND_COST_READINESS.md",
        "experiments/E2220_GENERATED_EXPECTATION_ADDENDUM.md"})
    for folder in ("results/preparation/20261119_vocabulary_calibration",run.OUT+"/preparation"):
        paths.update(path.relative_to(ROOT).as_posix() for path in (ROOT/folder).rglob("*") if path.is_file())
    bindings={path:run.files.digest(ROOT/path) for path in sorted(paths)}
    assert not (ROOT/run.OUT/"preparation/full_rehearsal_bindings.json").exists()
    run.write(run.OUT+"/preparation/full_rehearsal_bindings.json",
              dict(bindings=bindings,actual_payload_reads=0,protected_payload_reads=0))
    out=run.OUT+"/owned/"+str(time.time_ns())
    run.write(out+"/started.json",dict(actual_payload_reads=0,protected_payload_reads=0))
    path=out+"/invented_prior_result.json.gz"
    shutil.copyfile(ROOT/run.OWNED_SOURCE,ROOT/path)
    packet=run.load(run.OWNED_LAYOUT)
    run.write(out+"/invented_layout.json",packet)
    p=run.run_once(path,run.OWNED_SHA,packet["split"],packet["folds"],out,False,"0"*40,True)
    a=run.run_once(path,run.OWNED_SHA,packet["split"],packet["folds"],out,True,"0"*40,True)
    run.write(out+"/qualification.json",dict(status="PASS",producer=p,auditor=a,
        actual_payload_reads=0,protected_payload_reads=0))
    verifier.verify(out,True)
    assert all(run.files.digest(ROOT/path)==digest for path,digest in bindings.items())
    print(out)


if __name__=="__main__":
    main()
