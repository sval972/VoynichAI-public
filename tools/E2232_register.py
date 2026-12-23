"""Register the qualified production package before any manuscript source admission."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2232 as run
from tools import E2232_rehearse as rehearsal


def main():
    directory = sys.argv[1]
    qualification = directory+"/qualification.json"
    proof = run.load(qualification)
    assert proof["status"] == "PASS" and proof["conservative_max_seconds"] < run.HARD_SECONDS
    assert run.load(directory+"/independent_verification.json")["status"] == "PASS"
    old_path = proof["rehearsal_bindings"]
    old = run.load(old_path)["bindings"]
    assert all(run.files.digest(ROOT/path) == value for path,value in old.items())
    paths = rehearsal.code_paths() | set(old) | {old_path}
    paths.update(p.relative_to(ROOT).as_posix() for p in (ROOT/directory).rglob("*") if p.is_file())
    assert not paths & set(run.SOURCE)
    run.write(run.REG,dict(id="E2232",status="FROZEN_READY",sources=run.SOURCE,
        bindings={path:run.files.digest(ROOT/path) for path in sorted(paths)},qualification=qualification,
        source_role="DERIVED_TRAIN_VOCABULARY_STATE_COMPARISON",passes_per_file=dict(producer=1,auditor=1),
        maximum_extra_pure_technical_admissions_per_failed_unprotected_phase=1,
        maximum_output_only_zero_source_recovery=1,
        primary="PAGE minus RECORD normalized complete-width word likelihood",
        forecast_models=list(run.study.MODELS),new_generators=list(run.study.GEN_MODELS),
        original_generators=list(run.study.OLD_GEN),cohorts=19,new_scalar_rates=10,
        shared_rate_calibration="WORD_RESET reserve known cases, 1000/allgroupwords, positive12steps Beta2,2",
        common_reset_state_marginals=True,all_sequential_marginals_or_adjacent_pairs_matched=False,
        target_inventory_or_hand_section_Currier_labels_supplied=False,
        unfamiliar_word_probability_exactly_BASE_on_observed_history=True,
        reference="fitting-page empirical complete-word expert with physical-group-balanced prior",
        margin=.02,numeric_guard=1e-9,comparison_tolerance=1e-8,resamples=2000,
        full_support=dict(words=150,groups=20),reserve_support=dict(words=200,known_words=100,groups=6),
        generation_margins=list(run.study.base.MARGINS),generation_metrics=list(run.study.base.METRICS),
        oracle_page_bag_diagnostic_bundled=True,original_verdicts_regraded=False,
        original_units_groups_widths_pages_policies_preserved=True,
        adaptive_TRAIN=True,related_readings=True,pristine_confirmation=False,
        raw_protected_image_external_or_old_parent_body_admissions=False,
        limits=dict(seconds=run.HARD_SECONDS,memory_bytes=768*1024**2,main_bytes=run.MAIN_BYTES,
                    models_bytes=run.TABLE_BYTES,generation_bytes=run.GENERATION_BYTES,
                    package_bytes=run.PACKAGE_BYTES,progress_bytes=5*1024**2),
        source_history_note="data/metadata/20261120_VOCAB_STATE_HISTORY_REVIEW_NOTE.json"))
    print(run.REG)


if __name__ == "__main__":
    main()
