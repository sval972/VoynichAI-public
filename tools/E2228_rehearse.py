"""Bind one full original-volume owned delivery before actual source admission."""
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2228 as run
from tools import E2228_verify as verifier


def code_paths():
    paths = set()
    for module in list(sys.modules.values()):
        filename = getattr(module, "__file__", None)
        if filename:
            path = Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix == ".py":
                paths.add(path.relative_to(ROOT).as_posix())
    paths.update({run.PROTOCOL, run.OWNED_LAYOUT, "tools/E2228_rehearse.py", "tools/E2228_register.py",
                  "tools/E2228_qualify.py", "tools/qualify_return_hurdle.py",
                  "tools/benchmark_return_hurdle.py", "experiments/20261120_RETURN_HURDLE_DECISION.md",
                  "experiments/20261120_RETURN_HURDLE_ENDPOINTS.md",
                  "experiments/20261120_POST_RECALL_TRANSPORT_PRESELECTED_TRAIN.md",
                  "data/metadata/20261120_RETURN_HURDLE_META_source_history.json",
                  "data/metadata/20261120_RETURN_HURDLE_TABLE_source_history.json",
                  "data/metadata/20261120_RETURN_HURDLE_HISTORY_REVIEW_NOTE.json",
                  run.OUT+"/preparation/small/qualification.json",
                  "data/metadata/folio_split.json", "data/metadata/E005_development_folds.json"})
    paths.update(path.relative_to(ROOT).as_posix()
                 for path in (ROOT/"results/preparation/20261120_return_hurdle").rglob("*") if path.is_file())
    return paths


def main():
    small = run.load(run.OUT+"/preparation/small/qualification.json")
    assert small["status"] == "PASS" and small["native_entrypoint_branches"] == ["producer","auditor"]
    assert run.load("results/preparation/20261120_return_hurdle/benchmark_pair_check.json")["status"] == "PASS"
    nonce = str(time.time_ns())
    directory = run.OUT+"/owned/"+nonce
    binding_path = run.OUT+"/preparation/rehearsal_"+nonce+"_bindings.json"
    bindings = {path:run.files.digest(ROOT/path) for path in sorted(code_paths())}
    run.write(binding_path,dict(bindings=bindings,actual_native_admissions=0,actual_protected_admissions=0))
    run.write(directory+"/started.json",dict(actual_native_admissions=0,actual_protected_admissions=0,
                                             rehearsal_bindings=binding_path))
    try:
        layout = run.load(run.OWNED_LAYOUT)
        p = run.run_once(run.OWNED_SOURCE,layout["split"],layout["folds"],directory,False,"0"*40,True)
        a = run.run_once(run.OWNED_SOURCE,layout["split"],layout["folds"],directory,True,"0"*40,True)
        independent = verifier.verify(directory,True)
        conservative = 1.5*max(p["seconds"],a["seconds"],independent["seconds"])
        assert conservative < run.HARD_SECONDS
        assert all(run.files.digest(ROOT/path) == digest for path,digest in bindings.items())
        run.write(directory+"/qualification.json",dict(
            status="PASS",producer=p,auditor=a,independent=independent,
            conservative_max_seconds=conservative,rehearsal_bindings=binding_path,
            actual_native_admissions=0,actual_protected_admissions=0))
        print(directory)
    except BaseException as error:
        import traceback
        run.write(directory+"/owned_original_failure.json",dict(
            error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),
            actual_native_admissions=0,actual_protected_admissions=0,rehearsal_bindings=binding_path))
        raise


if __name__ == "__main__":
    main()
