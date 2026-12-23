"""Complete bound invented delivery before actual historical admission."""
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2229 as run
from tools import E2229_verify as verifier


def code_paths():
    paths = set()
    for module in list(sys.modules.values()):
        filename = getattr(module, "__file__", None)
        if filename:
            path = Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix == ".py":
                paths.add(path.relative_to(ROOT).as_posix())
    paths.update({run.CODE,run.PROTOCOL,"tools/E2229_verify.py","tools/E2229_qualify.py",
                  "tools/E2229_rehearse.py","tools/E2229_register.py","tools/benchmark_readable_hurdle.py",
                  "tools/readable_hurdle_study.py","experiments/20261120_READABLE_HURDLE_DECISION.md",
                  "data/metadata/20261120_READABLE_HURDLE_META_HISTORY.json",
                  "data/metadata/20261120_READABLE_HURDLE_TABLE_HISTORY.json",
                  "data/metadata/20261120_READABLE_HURDLE_HISTORY_REVIEW_NOTE.json"})
    paths.update(run.OWNED_SOURCE)
    paths.update(path.relative_to(ROOT).as_posix()
                 for path in (ROOT/"results/preparation/20261120_readable_hurdle").rglob("*") if path.is_file())
    return paths


def main():
    preparation = "results/preparation/20261120_readable_hurdle"
    small = run.load(preparation+"/qualification_fast.json")
    assert small["status"] == "PASS" and small["native_entrypoint_branches"] == ["producer","auditor"]
    for phase in ("producer","auditor"):
        assert run.load(preparation+"/benchmark_fast_"+phase+".json")["status"] == "PASS"
    nonce = str(time.time_ns())
    out = run.OUT+"/owned/"+nonce
    binding_path = run.OUT+"/preparation/rehearsal_"+nonce+"_bindings.json"
    bindings = {path:run.files.digest(ROOT/path) for path in sorted(code_paths())}
    run.write(binding_path,dict(bindings=bindings,actual_source_admissions=0))
    run.write(out+"/started.json",dict(actual_source_admissions=0,rehearsal_bindings=binding_path))
    try:
        p = run.run_once(run.OWNED_SOURCE,out,False,"0"*40,True)
        a = run.run_once(run.OWNED_SOURCE,out,True,"0"*40,True)
        independent = verifier.verify(out)
        conservative = 1.5*max(p["seconds"],a["seconds"],independent["seconds"])
        assert conservative < run.HARD_SECONDS
        assert all(run.files.digest(ROOT/path) == digest for path,digest in bindings.items())
        run.write(out+"/qualification.json",dict(status="PASS",producer=p,auditor=a,
            independent=independent,conservative_max_seconds=conservative,
            rehearsal_bindings=binding_path,actual_source_admissions=0))
        print(out,flush=True)
    except BaseException as error:
        import traceback
        run.write(out+"/owned_original_failure.json",dict(error_type=type(error).__name__,error=str(error),
            traceback=traceback.format_exc(),actual_source_admissions=0,rehearsal_bindings=binding_path))
        raise


if __name__ == "__main__":
    main()
