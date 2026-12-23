"""Register the fully delivered readable calibration with native admissions zero."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2219 as run


def main(directory):
    assert directory.startswith(run.OUT+"/owned/") and ".." not in directory
    qualification = directory+"/qualification.json"
    assert run.load(qualification)["status"] == "PASS"
    assert run.load(directory+"/independent_verification.json")["status"] == "PASS"
    assert run.load(run.OUT+"/preparation/guards/qualification.json")["status"] == "PASS"
    preparation = "results/preparation/20261119_readable_vocabulary"
    assert run.load(preparation+"/math_qualification.json")["status"] == "PASS"
    assert run.load(preparation+"/pipeline_math_qualification.json")["status"] == "PASS"
    assert run.load(run.OUT+"/preparation/final_regressions.json")["tests"] == 84
    rehearsal = run.load(run.OUT+"/preparation/full_rehearsal_bindings.json")
    correction = run.load(run.OUT+"/preparation/output_table_recovery/frozen_recovery.json")
    changed = [path for path,digest in rehearsal["bindings"].items()
               if run.files.digest(ROOT/path) != digest]
    assert changed == correction["allowed_modified_original_bindings"] == ["tools/E2219.py"]
    assert rehearsal["bindings"]["tools/E2219.py"] == correction["old_code_sha256"]
    assert run.files.digest(ROOT/"tools/E2219.py") == correction["new_code_sha256"]
    final_bindings = run.load(run.OUT+"/preparation/final_rehearsal_bindings.json")
    assert all(run.files.digest(ROOT/path) == digest for path,digest in final_bindings["bindings"].items())
    paths = set()
    for module in list(sys.modules.values()):
        filename = getattr(module, "__file__", None)
        if filename:
            path = Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix == ".py":
                paths.add(path.relative_to(ROOT).as_posix())
    for folder in (directory, run.OUT+"/preparation", preparation):
        paths.update(path.relative_to(ROOT).as_posix()
                     for path in (ROOT/folder).rglob("*") if path.is_file())
    paths.update({run.PROTOCOL, "tools/E2219_verify.py", "tools/E2219_register.py",
        "tools/E2219_qualify.py", "tools/E2219_rehearse.py", "tools/E2219_finalize_owned.py",
        "experiments/E2219_AUDITOR_TABLE_SERIALIZATION_RECOVERY.md",
        "experiments/20261119_READABLE_VOCABULARY_DECISION.md",
        "reports/E2219_MATH_AND_COST_READINESS.md", "reports/E2219_READINESS_REPORT.md",
        "data/metadata/20261119_READABLE_VOCAB_E2209_source_history.json",
        "data/metadata/E2209_closure.json", "tools/lookup_source_history.py"})
    assert not set(run.SOURCE) & paths
    registration = dict(id="E2219", status="FROZEN_READY", source=run.SOURCE,
        bindings={path:run.files.digest(ROOT/path) for path in sorted(paths)},
        qualification=qualification, native_passes=dict(producer=1, auditor=1),
        maximum_extra_technical_admissions_per_failed_phase=1,
        recovery="Separately documented/frozen pure technical correction with every scientific choice and original preserved",
        source_history="data/metadata/20261119_READABLE_VOCAB_E2209_source_history.json",
        manual_history="E2209 closure/receipts, E2198/E013 paired historical provenance and extensive reuse",
        literal_input_role="DERIVED_E2198_HISTORICAL_PAIRED_FRAMES",
        admission_role="DERIVED_E2209_HISTORICAL_PAIRED_FRAMES",
        actual_input_admissions_at_registration=0, protected_passes=0,
        original_source_archive_admissions=0, original_table_and_generation_body_admissions=0,
        preserved_records=7985, preserved_paired_words=46176, native_page_events=123,
        primary="Equal-page observed minus before-target unfamiliar probability in both historical forms",
        models=["FRESH"], forms=list(run.study.FORMS), primary_margin=.02,
        primary_and_paired_seed=2219000, same_width_companion_seed=2219100,
        group_resamples=2000, statistical_guard=1e-9, numerical_tolerance=1e-8,
        source_alphabet_preserved=True, SPACE_moved_only_in_internal_index=True,
        maximum_alphabet=256, maximum_word_width=512, original_first_source_words_omitted=True,
        original_case_Unicode_combining_private_use_and_uncertainty_preserved=True,
        original_fitting_frame_and_stock_hashes_required=True,
        added_final_EOS_model_event_per_fitting_run=True,
        matched_native_word_frozen_EOS_and_strength20_page_adaptation=True,
        independent_Counter_audit_and_saved_output_reconstruction=True,
        owned_output_finalization_recovery_used=1,extra_owned_input_admissions=0,
        original_owned_failure_preserved=True,
        all_target_values_retained=True, new_generation_cohorts=0,
        complete_historical_generation_under_current_law="UNASSESSED",
        previous_joint_failures_preserved=True, previous_scores_decoded_unused=True,
        cross_corpus_numerical_ranking=False, preparation_blocks=2,
        uncertainty="Heavily reused one edition, correlated forms, editorial selection, supplied widths/alphabet/layout and fixed-fit resampling",
        bounds=dict(seconds_per_phase=2400, working_set_bytes=768*1024**2,
                    main_bytes=run.MAIN_BYTES, table_bytes=run.TABLE_BYTES,
                    package_bytes=run.PACKAGE_BYTES),
        new_raw_manuscript_protected_images_external_contact_cloud_publication_admissions=0)
    run.write(run.REG, registration)
    print("REGISTERED", len(paths), "bindings, actual admissions0")


if __name__ == "__main__":
    main(sys.argv[1])
