"""Register a fully rehearsed crossed-law attribution without native input reads."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2215 as run


def main(directory):
    assert directory.startswith(run.OUT+"/owned/") and ".." not in directory
    qualification = directory+"/qualification.json"
    assert run.load(qualification)["status"] == "PASS"
    verification = run.load(directory+"/independent_verification.json")
    assert verification["status"] == "PASS"
    assert run.load(run.OUT+"/preparation/final/qualification.json")["status"] == "PASS"
    assert run.load(run.OUT+"/preparation/regressions.json")["tests"] == 84
    rehearsal = run.load(run.OUT+"/preparation/full_rehearsal_bindings.json")
    assert all(run.files.digest(ROOT/path) == expected for path, expected in rehearsal["bindings"].items())
    paths = set()
    for module in list(sys.modules.values()):
        filename = getattr(module, "__file__", None)
        if filename:
            path = Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix == ".py":
                paths.add(path.relative_to(ROOT).as_posix())
    for folder in (directory, run.OUT+"/preparation",
                   "results/preparation/20261119_crossed_stopping_extent",
                   "results/preparation/20261119_crossed_table_reconstruction"):
        paths.update(path.relative_to(ROOT).as_posix()
                     for path in (ROOT/folder).rglob("*") if path.is_file())
    paths.update({
        run.PROTOCOL, "tools/E2215_verify.py", "tools/E2215_qualify.py", "tools/E2215_register.py",
        "tools/qualify_crossed_stopping_extent.py", "tools/qualify_crossed_table_reconstruction.py",
        "reports/E2215_READINESS_REPORT.md",
        "reports/20261119_CROSSED_STOPPING_EXTENT_MATH_READINESS.md",
        "reports/RESEARCH_REVIEW_20261119_PHYSICAL_LIMITS_AND_FACTORIAL_CONTROLS.md",
        "experiments/20261119_CROSSED_STOPPING_EXTENT_DECISION.md",
        "data/metadata/20261119_FACTORIAL_E2212_source_history.json",
        "data/metadata/20261119_FACTORIAL_TABLES_source_history.json",
        "data/metadata/E2212_closure.json", "data/metadata/E2214_closure.json",
        "data/metadata/folio_split.json", "data/metadata/E005_development_folds.json",
        "tools/lookup_source_history.py"})
    assert not set(run.SOURCE) & paths
    registration = dict(
        id="E2215", status="FROZEN_READY", source=run.SOURCE,
        bindings={path: run.files.digest(ROOT/path) for path in sorted(paths)},
        qualification=qualification,
        native_passes=dict(producer=1, auditor=1),
        maximum_extra_technical_admissions_per_failed_phase=1,
        recovery="Separately documented and frozen pure technical correction preserving all scientific choices and originals",
        literal_input_container_role="DERIVED_E2211_ALL_TRAIN_FRAMES",
        admission_role="DERIVED_E2212_ALL_TRAIN_FRAMES",
        original_table_reconstruction_sha256=run.TABLE_SHA, original_table_body_admissions=0,
        source_history="data/metadata/20261119_FACTORIAL_E2212_source_history.json",
        manual_history="E2212 closure/receipts and declared prior derived TRAIN ancestry",
        actual_native_input_admissions_at_registration=0, protected_passes=0,
        models=list(run.MODELS), matched_width_diagonals=list(run.DIAGONALS),
        seed_policy="Original E2212 width-specific group and draw seeds",
        primary="Equal-group absolute EXTENT_ONLY unfamiliarity error minus absolute END_ONLY error",
        primary_margin=.02, primary_seeds=[2215000,2315000], group_resamples=2000,
        statistical_guard=1e-9, numerical_tolerance=1e-8,
        uncertainty="Conditioned on existing fits and nineteen draws, omits refitting/adaptive-selection/full-Monte-Carlo uncertainty",
        preparation_blocks=2, native_count_obstruction_prospectively_known=True,
        source_numeric_results_declared_reused=True,
        bounds=dict(seconds_per_phase=900, working_set_bytes=768*1024**2,
                    max_extent=512, main_bytes=12*1024**2, tables_bytes=8*1024**2,
                    sidecar_bytes=8*1024**2, package_bytes=256*1024**2),
        new_raw_images_external_protected_admissions=0)
    run.write(run.REG, registration)
    print("REGISTERED", len(paths), "bindings, native admissions0")


if __name__ == "__main__":
    main(sys.argv[1])
