"""Freeze the qualified boundary package without reading its actual input archive."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2213 as run


def main():
    assert run.load("results/E2213/preparation/final_guarded/qualification.json")["status"] == "PASS"
    assert run.load("results/E2213/preparation/extra_guard_qualification.json")["status"] == "PASS"
    assert run.load("results/E2213/preparation/regressions.json")["tests"] == 84
    for directory in ("full_owned", "full_owned_positive"):
        assert run.load("results/E2213/preparation/final_guarded/"+directory+
                        "/selection_verification.json")["status"] == "PASS"
    assert run.load("results/E2213/preparation/final_guarded/image_owned/results/E2213/"
                    "physical_verification.json")["status"] == "PASS"
    paths = set()
    for module in list(sys.modules.values()):
        filename = getattr(module, "__file__", None)
        if filename is None:
            continue
        file = Path(filename).resolve()
        if file.is_relative_to(ROOT) and file.suffix == ".py":
            paths.add(file.relative_to(ROOT).as_posix())
    for folder in ("results/E2213/preparation",):
        paths.update(path.relative_to(ROOT).as_posix()
                     for path in (ROOT/folder).rglob("*") if path.is_file())
    paths.update({
        run.PALETTE, run.PROTOCOL, "tools/E2213_verify.py", "tools/E2213_qualify.py",
        "tools/E2213_register.py", "reports/E2213_READINESS_REPORT.md",
        "reports/RESEARCH_REVIEW_20261119_ENDINGS_AND_PHYSICAL_BOUNDARIES.md",
        "experiments/20261119_PHYSICAL_UNSUPPORTED_BOUNDARY_DECISION.md",
        "experiments/20261118_E2192_CANDIDATE_DECISION.md",
        "data/metadata/20261119_BOUNDARY_f105v_source_history.json",
        "data/metadata/20261119_BOUNDARY_E2210_source_history.json",
        "data/metadata/20261107_collation_discovery_closure.json",
        "data/metadata/20261107_minim_physical_scope_screen.json",
        "data/metadata/E2210_closure.json", "data/metadata/E2192_closure.json",
        "data/metadata/folio_split.json", "data/metadata/E005_development_folds.json",
        "data/metadata/yale_canvases.json",
        "reports/E1552_WHOLEWORD_IDENTITY_READINESS_REPORT.md",
        "tools/lookup_source_history.py"})
    assert run.SOURCE not in paths and run.IMAGE not in paths
    registration = dict(
        id="E2213", status="FROZEN_READY", source={run.SOURCE: run.SOURCE_SHA},
        bindings={path: run.digest(path) for path in sorted(paths)},
        native_passes=dict(producer=1, auditor=1), protected_passes=0,
        literal_container_role="DERIVED_E2208_ALL_TRAIN_FRAMES",
        admission_role="DERIVED_E2210_TRAIN_F105V",
        qualification="results/E2213/preparation/final_guarded/qualification.json",
        image=dict(url=run.URL, page=run.PAGE, dimensions=run.DIMENSIONS,
                   maximum_attempts=2, second_attempt="ZERO_BYTE_TRANSPORT_FAILURE_ONLY",
                   navigation_views=1, original_pixel_strips=3, maximum_strip_height=240),
        bounds=dict(seconds_per_text_phase=30, working_set_bytes=768*1024**2,
                    source_bytes=8*1024**2, package_bytes=32*1024**2,
                    maximum_observation_seconds=3600),
        independent_physical_annotation=False, primed_single_observer=True,
        native_source_reads_at_registration=0, manuscript_pixels_at_registration=0,
        preparation_blocks=1, original_closures_and_public_quarantine_preserved=True)
    run.save(run.REG, registration)
    print("REGISTERED", len(paths), "bindings, native source reads0, manuscript pixels0")


if __name__ == "__main__":
    main()
