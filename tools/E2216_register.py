"""Register a completely rehearsed spelling-driven width study with no input reads."""
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2216 as run


def main(directory):
    assert directory.startswith(run.OUT+"/owned/") and ".." not in directory
    qualification=directory+"/qualification.json"
    assert run.load(qualification)["status"]=="PASS"
    assert run.load(directory+"/independent_verification.json")["status"]=="PASS"
    assert run.load(run.OUT+"/preparation/final_repair1/qualification.json")["status"]=="PASS"
    assert run.load(run.OUT+"/preparation/regressions_repair1.json")["tests"]==84
    rehearsal=run.load(run.OUT+"/preparation/full_rehearsal_repair1_bindings.json")
    assert all(run.files.digest(ROOT/path)==expected for path,expected in rehearsal["bindings"].items())
    paths=set()
    for module in list(sys.modules.values()):
        filename=getattr(module,"__file__",None)
        if filename:
            path=Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix==".py":
                paths.add(path.relative_to(ROOT).as_posix())
    for folder in (directory,run.OUT+"/preparation",
                   "results/preparation/20261119_endogenous_width",
                   "results/preparation/20261119_endogenous_width_repair1"):
        paths.update(path.relative_to(ROOT).as_posix() for path in (ROOT/folder).rglob("*") if path.is_file())
    paths.update({run.PROTOCOL,"tools/E2216_verify.py","tools/E2216_qualify.py",
        "tools/E2216_register.py","tools/E2216_rehearse.py","tools/qualify_endogenous_width.py",
        "tools/benchmark_endogenous_width.py","experiments/E2216_NUMERICAL_PREPARATION_CORRECTION.md",
        "experiments/20261119_ENDOGENOUS_WIDTH_DECISION.md","reports/E2216_MATH_AND_COST_READINESS.md",
        "reports/E2216_READINESS_REPORT.md","data/metadata/20261119_ENDOGENOUS_E2215_source_history.json",
        "data/metadata/E2215_closure.json","data/metadata/folio_split.json",
        "data/metadata/E005_development_folds.json","tools/lookup_source_history.py"})
    assert not set(run.SOURCE)&paths
    registration=dict(id="E2216",status="FROZEN_READY",source=run.SOURCE,
        bindings={path:run.files.digest(ROOT/path) for path in sorted(paths)},qualification=qualification,
        native_passes=dict(producer=1,auditor=1),maximum_extra_technical_admissions_per_failed_phase=1,
        recovery="Separately documented/frozen pure technical correction preserving original failures and every scientific choice",
        literal_input_container_role="DERIVED_E2212_ALL_TRAIN_FRAMES",
        admission_role="DERIVED_E2215_ALL_TRAIN_FRAMES",
        original_table_reconstruction_sha256=run.TABLE_SHA,original_table_body_admissions=0,
        source_history="data/metadata/20261119_ENDOGENOUS_E2215_source_history.json",
        manual_history="E2215 closure/report/registry and declared adaptive strict TRAIN ancestry",
        actual_native_input_admissions_at_registration=0,protected_passes=0,
        models=list(run.MODELS),primary="Both ENDOGENOUS minus LOCAL and RENEWAL complete record scores",
        primary_margin=.005,primary_seeds=[2216000,2316000],group_resamples=2000,
        secondary_count_error_margin=.05,secondary_count_error_seeds=[2216900,2316900],
        statistical_guard=1e-9,numerical_tolerance=1e-8,preparation_blocks=2,
        uncertainty="Existing fitted models and nineteen draws only, refitting/selection/full Monte Carlo omitted",
        source_numeric_results_declared_reused=True,preparation_numerical_recovery_used=1,
        initial_cost_1800s_park_retained=True,final_cap_amended_before_native=True,
        bounds=dict(seconds_per_phase=2400,working_set_bytes=768*1024**2,max_extent=512,
                    main_bytes=12*1024**2,tables_bytes=8*1024**2,sidecar_bytes=8*1024**2,package_bytes=256*1024**2),
        new_raw_images_external_protected_admissions=0)
    run.write(run.REG,registration)
    print("REGISTERED",len(paths),"bindings, native admissions0")


if __name__=="__main__":
    main(sys.argv[1])
