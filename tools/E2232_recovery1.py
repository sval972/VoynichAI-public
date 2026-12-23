"""Run the frozen E2232 phases with durable process records after host interruption."""
import hashlib
import json
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
REG = ROOT / "data/metadata/E2232_recovery1_registration.json"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    phase = sys.argv[1]
    assert phase in ("preflight", "producer", "auditor", "verify")
    recovery = read(REG)
    assert recovery["status"] == "REGISTERED_TECHNICAL_RECOVERY"
    assert all(digest(ROOT / path) == sha for path, sha in recovery["bindings"].items())
    runtime = ROOT / recovery["runtime"]
    if phase != "preflight":
        write(runtime / (phase + "_process.json"), dict(
            pid=os.getpid(), phase=phase, started_unix=time.time(),
            freeze_commit=recovery["freeze_commit"], original_source_admissions=0))
    from tools import E2232 as run
    from tools import E2232_verify as verifier
    original = run.load(run.REG)
    assert original["sources"] == run.SOURCE == recovery["sources"]
    assert all(run.files.digest(ROOT / path) == sha for path, sha in original["bindings"].items())
    assert run.subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() == recovery["freeze_commit"]
    for path in (run.REG, run.CODE, run.PROTOCOL):
        assert hashlib.sha256(run.subprocess.check_output(
            ["git", "show", recovery["freeze_commit"] + ":" + path], cwd=ROOT)).hexdigest() == run.files.digest(ROOT / path)
    assert run.load(original["qualification"])["status"] == "PASS"
    assert not (ROOT / run.OUT / "producer_complete.json").exists()
    partial = read(ROOT / recovery["partial_manifest"])
    assert all(digest(ROOT / path) == sha for path, sha in partial["files"].items())
    if phase == "preflight":
        print("RECOVERY_PREFLIGHT_PASS", flush=True)
        return
    out = recovery["output"]
    try:
        if phase == "verify":
            result = verifier.verify(out)
        else:
            if phase == "auditor":
                assert run.load(out + "/producer_complete.json")["status"] == "COMPLETE"
            split, folds = run.layout(False)
            result = run.run_once(run.SOURCE, split, folds, out,
                                  phase == "auditor", recovery["freeze_commit"])
        write(runtime / (phase + "_finished.json"), dict(
            status="COMPLETE", phase=phase, pid=os.getpid(), ended_unix=time.time(),
            result_status=result["status"], outcome=result.get("outcome")))
        print(json.dumps(result), flush=True)
    except BaseException as error:
        import traceback
        write(runtime / (phase + "_driver_failure.json"), dict(
            status="FAILED", phase=phase, pid=os.getpid(), ended_unix=time.time(),
            error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc()))
        raise


if __name__ == "__main__":
    main()
