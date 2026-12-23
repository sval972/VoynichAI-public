"""Register the qualified historical control before actual source admission."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2229 as run
from tools import E2229_rehearse as rehearsal


def main():
    directory = sys.argv[1]
    qualification = directory+"/qualification.json"
    proof = run.load(qualification)
    assert proof["status"] == "PASS" and proof["conservative_max_seconds"] < run.HARD_SECONDS
    assert run.load(directory+"/independent_verification.json")["status"] == "PASS"
    old_path = proof["rehearsal_bindings"]
    old = run.load(old_path)["bindings"]
    assert all(run.files.digest(ROOT/path) == digest for path,digest in old.items())
    paths = rehearsal.code_paths() | set(old) | {old_path}
    paths.update(path.relative_to(ROOT).as_posix() for path in (ROOT/directory).rglob("*") if path.is_file())
    assert not paths & set(run.SOURCE)
    bindings = {path:run.files.digest(ROOT/path) for path in sorted(paths)}
    run.write(run.REG,dict(id="E2229",status="FROZEN_READY",sources=run.SOURCE,bindings=bindings,
        qualification=qualification,source_role="DERIVED_E2225_HISTORICAL_PAIRED_FRAMES_AND_MODEL_DEFINITIONS",
        passes_per_file=dict(producer=1,auditor=1),
        maximum_extra_pure_technical_admissions_per_failed_unprotected_phase=1,
        maximum_output_only_zero_source_recovery=1,
        models=list(run.study.MODELS),forms=list(run.study.FORMS),generation_cohorts=19,
        page_selection="four per original fold by SHA256 UTF8 E2229|literal-page-id then literal-page-id",
        primary="recurrence of HURDLE_FRESH near-relative deficit in both historical forms",
        deficit="actual above max19 AND actual-minus-mean > .005",
        enclosure="actual within inclusive range19 AND absolute mean error <= .005",
        support=dict(reserve_words=200,reserve_events=6,held_records=200,held_events=20,
                     near_pair_instances=50,near_positive_events=10,forecast_words=150,forecast_events=20),
        parameters=dict(new_vocabulary_intercepts=10,new_return_intercepts=20,slopes=1,
                        return_pseudo_events_per_class=2,return_pseudo_weight_each=1.,
                        reserve_weight="1/all retained words per source event",
                        old_spelling_prior_and_stock_changes=0),
        limits=dict(seconds=run.HARD_SECONDS,memory_bytes=768*1024**2,main_bytes=run.MAIN_BYTES,
                    model_bytes=run.TABLE_BYTES,generation_bytes=run.GENERATION_BYTES,
                    package_bytes=run.PACKAGE_BYTES,progress_bytes=5*1024**2),
        source_history_note="data/metadata/20261120_READABLE_HURDLE_HISTORY_REVIEW_NOTE.json",
        all_reserve_fits_before_held_forecasts=True,each_generator_uses_own_history=True,
        related_forms=True,reused_adaptive_historical_source=True,pristine_confirmation=False,
        native_analysis=False,whole_composite_JSON_decoding_explicit=True,
        protected_raw_image_external_access=False,original_source_table_generation_bodies=False,
        numeric_guard=1e-9,comparison_tolerance=1e-8,
        inference_seed=2229100,generation_seed=222900000))
    print(run.REG+" "+str(len(bindings))+" bindings")


if __name__ == "__main__":
    main()
