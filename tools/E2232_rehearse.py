"""Bind the full original-volume owned production, audit and new-output proof."""
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2232 as run
from tools import E2232_verify as verifier


def code_paths():
    paths = set()
    for module in list(sys.modules.values()):
        filename = getattr(module,"__file__",None)
        if filename:
            path = Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix == ".py":
                paths.add(path.relative_to(ROOT).as_posix())
    paths.update({run.CODE,run.PROTOCOL,run.OWNED_LAYOUT,
        "tools/E2232_verify.py","tools/E2232_qualify.py","tools/E2232_rehearse.py","tools/E2232_register.py",
        "tools/qualify_page_vocabulary_profiles.py","tools/benchmark_page_vocabulary_profiles.py",
        "src/statistics/page_vocabulary_profiles.py","tools/page_vocabulary_study.py",
        "experiments/20261120_VOCAB_STATE_DECISION.md","reports/E2232_PREPARATION1_REPORT.md",
        "data/metadata/20261120_VOCAB_STATE_FRAME_HISTORY.json",
        "data/metadata/20261120_VOCAB_STATE_MODEL_HISTORY.json",
        "data/metadata/20261120_VOCAB_STATE_HISTORY_REVIEW_NOTE.json",
        "data/metadata/folio_split.json","data/metadata/E005_development_folds.json"})
    paths.update(run.OWNED_SOURCE)
    paths.update(p.relative_to(ROOT).as_posix() for p in
                 (ROOT/"results/preparation/20261120_vocab_state").rglob("*") if p.is_file())
    paths.update(p.relative_to(ROOT).as_posix() for p in
                 (ROOT/(run.OUT+"/preparation/small")).rglob("*") if p.is_file())
    return paths


def main():
    small = run.load("results/preparation/20261120_vocab_state/full_qualification.json")
    assert small["status"] == "PASS" and small["native_entrypoint_branches"] == ["producer","auditor"]
    assert run.load("results/preparation/20261120_vocab_state/benchmark_pair_check.json")["status"] == "PASS"
    nonce = str(time.time_ns())
    directory = run.OUT+"/owned/"+nonce
    binding_path = run.OUT+"/preparation/rehearsal_"+nonce+"_bindings.json"
    bindings = {path:run.files.digest(ROOT/path) for path in sorted(code_paths())}
    run.write(binding_path,dict(bindings=bindings,actual_source_admissions=0))
    run.write(directory+"/started.json",dict(actual_source_admissions=0,rehearsal_bindings=binding_path))
    print("OWNED_STARTED "+directory,flush=True)
    try:
        split,folds = run.layout(True)
        p = run.run_once(run.OWNED_SOURCE,split,folds,directory,False,"0"*40,True)
        print("OWNED_PRODUCER_COMPLETE",flush=True)
        a = run.run_once(run.OWNED_SOURCE,split,folds,directory,True,"0"*40,True)
        print("OWNED_AUDITOR_COMPLETE",flush=True)
        independent = verifier.verify(directory)
        conservative = 1.5*max(p["seconds"],a["seconds"],independent["seconds"])
        assert conservative < run.HARD_SECONDS
        assert all(run.files.digest(ROOT/path) == value for path,value in bindings.items())
        run.write(directory+"/qualification.json",dict(status="PASS",producer=p,auditor=a,
            independent=independent,conservative_max_seconds=conservative,rehearsal_bindings=binding_path,
            actual_source_admissions=0))
        print("OWNED_PASS "+directory,flush=True)
    except BaseException as error:
        import traceback
        run.write(directory+"/owned_original_failure.json",dict(error_type=type(error).__name__,
            error=str(error),traceback=traceback.format_exc(),actual_source_admissions=0,
            rehearsal_bindings=binding_path))
        raise


if __name__ == "__main__":
    main()
