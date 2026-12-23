"""Register the new full-row study from completed source-free qualifications."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2214 as run

base = run.base


def main():
    qualification = "results/E2214/preparation/recovery1/qualification.json"
    assert base.load(qualification)["status"] == "PASS"
    assert base.load("results/E2214/preparation/recovery1/selection_verification.json")["status"] == "PASS"
    assert base.load("results/E2214/preparation/recovery1/image_owned/results/E2214/"
                     "physical_verification.json")["status"] == "PASS"
    assert base.load("results/E2214/preparation/regressions.json")["tests"] == 84
    paths = set()
    for module in list(sys.modules.values()):
        filename = getattr(module, "__file__", None)
        if filename:
            path = Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix == ".py":
                paths.add(path.relative_to(ROOT).as_posix())
    paths.update(path.relative_to(ROOT).as_posix()
                 for path in (ROOT/"results/E2214/preparation").rglob("*") if path.is_file())
    paths.update({
        run.PROTOCOL, base.PALETTE, "tools/E2214_register.py", "tools/E2214_verify.py",
        "tools/E2214_qualify.py", "tools/E2213_verify.py",
        "reports/E2214_READINESS_REPORT.md",
        "experiments/20261119_FULL_ROW_BOUNDARY_DECISION.md",
        "data/metadata/E2213_closure.json", "data/metadata/folio_split.json",
        "data/metadata/E005_development_folds.json", "data/metadata/yale_canvases.json",
        "data/metadata/20261119_FULLROW_E2213_source_history.json",
        "data/metadata/20261119_FULLROW_f105v_source_history.json",
        "data/metadata/20261107_collation_discovery_closure.json",
        "experiments/20261118_E2192_CANDIDATE_DECISION.md",
        "reports/E2213_PHYSICAL_BOUNDARY_SELECTION_REPORT.md",
        "results/E2213/preparation/final_guarded/qualification.json",
        "tools/lookup_source_history.py"})
    assert run.SOURCE not in paths and run.IMAGE not in paths
    registration = dict(
        id="E2214", status="FROZEN_READY", source={run.SOURCE: run.SOURCE_SHA},
        qualification=qualification, bindings={path: base.digest(path) for path in sorted(paths)},
        native_passes=dict(producer=1, auditor=1), protected_passes=0,
        input_role="DERIVED_E2210_TRAIN_F105V_BOUNDARY_PANEL",
        admission_role="DERIVED_E2213_FIXED_TRAIN_CASES",
        source_history="data/metadata/20261119_FULLROW_E2213_source_history.json",
        manual_history="E2213 closure, exact new output identity, zero original image requests",
        post_outcome_control_design=True, prior_case_identities_preserved=True,
        original_short_window_outcome_preserved=True, preparation_blocks=1,
        actual_source_passes_at_registration=0, manuscript_pixels_at_registration=0,
        image=dict(url=base.URL, dimensions=base.DIMENSIONS, maximum_attempts=2,
                   second_attempt="ZERO_BYTE_TRANSPORT_FAILURE_ONLY",
                   navigation_views=1, original_pixel_strips=3, maximum_strip_height=240),
        bounds=dict(text_phase_seconds=30, working_set_bytes=768*1024**2,
                    source_bytes=8*1024**2, package_bytes=32*1024**2,
                    observation_seconds=3600),
        primed_single_observer=True, independent_physical_annotation=False)
    base.save(run.REG, registration)
    print("REGISTERED", len(paths), "bindings, original source reads0, manuscript pixels0")


if __name__ == "__main__":
    main()
