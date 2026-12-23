"""Register the qualified historical selection comparison with native input closed."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2224 as run


def main(directory):
    assert directory.startswith(run.OUT+"/owned/") and ".." not in directory
    qualification = directory+"/qualification.json"
    assert run.load(qualification)["status"] == "PASS"
    assert run.load(directory+"/independent_verification.json")["status"] == "PASS"
    assert run.load(run.OUT+"/preparation/final_small/qualification.json")["native_entrypoint_branches"] == ["producer", "auditor"]
    assert run.load(run.OUT+"/preparation/post_implementation_regressions.json")["tests"] == 84
    prep = "results/preparation/20261120_readable_word_selection"
    assert run.load(prep+"/math_qualification.json")["status"] == "PASS"
    assert run.load(prep+"/resource_decision.json")["revised_seconds"] == run.HARD_SECONDS
    assert max(row["conservative_full_seconds"] for row in run.load(prep+"/cost_forecast.json")["timings"].values()) < run.HARD_SECONDS
    rehearsal = run.load(run.OUT+"/preparation/full_rehearsal_bindings.json")
    assert all(run.files.digest(ROOT/path) == expected for path, expected in rehearsal["bindings"].items())
    paths = set()
    for module in list(sys.modules.values()):
        filename = getattr(module, "__file__", None)
        if filename:
            path = Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix == ".py":
                paths.add(path.relative_to(ROOT).as_posix())
    for folder in (directory, run.OUT+"/preparation", prep):
        paths.update(path.relative_to(ROOT).as_posix() for path in (ROOT/folder).rglob("*") if path.is_file())
    paths.update({run.PROTOCOL, "tools/E2224_verify.py", "tools/E2224_register.py",
        "tools/E2224_rehearse.py", "tools/E2224_qualify.py", "tools/qualify_readable_word_selection.py",
        "tools/benchmark_readable_word_selection.py", "experiments/20261120_READABLE_WORD_SELECTION_DECISION.md",
        "reports/E2224_MATH_AND_COST_READINESS.md", "reports/E2224_READINESS_REPORT.md",
        "data/metadata/20261120_READABLE_REUSE_E2219_source_history.json", "data/metadata/E2219_closure.json",
        "reports/E1338_HISTORICAL_EXACT_REUSE_CONTROL_REPORT.md", "reports/E1339_HISTORICAL_REPEAT_CALIBRATION_REPORT.md",
        "reports/E1340_MATCHED_HISTORICAL_LAGS_REPORT.md", "reports/E1381_HISTORICAL_SUBSTITUTION_CONCENTRATION_REPORT.md",
        "reports/E2198_HISTORICAL_SPAN_EXPANSION_REPORT.md", "reports/E2209_READABLE_EDIT_CEILING_REPORT.md",
        "reports/E2219_READABLE_VOCABULARY_REPORT.md", "reports/E2221_SHARED_VOCABULARY_REUSE_REPORT.md",
        "reports/E2222_FITTING_FREQUENCY_REPORT.md", "tools/lookup_source_history.py"})
    assert not set(run.SOURCE)&paths
    registration = dict(id="E2224", status="FROZEN_READY", source=run.SOURCE,
        bindings={path:run.files.digest(ROOT/path) for path in sorted(paths)}, qualification=qualification,
        native_passes=dict(producer=1, auditor=1), maximum_extra_technical_admissions_per_failed_phase=1,
        maximum_output_only_finalization_recovery=1,
        recovery="Separately documented pure technical correction, original science and failures preserved",
        source_history="data/metadata/20261120_READABLE_REUSE_E2219_source_history.json",
        manual_history="E2219 report/receipts/closure and E2209/E2198/E013 source ancestry",
        literal_input_role="DERIVED_E2209_HISTORICAL_PAIRED_FRAMES",
        admission_role="DERIVED_E2219_HISTORICAL_PAIRED_FRAMES", actual_admissions_at_registration=0,
        original_source_archive_table_generation_body_admissions=0, protected_or_native_source_admissions=0,
        models=list(run.MODELS), original_spelling_parameters_changed=0, original_stock_changes=0,
        common_class_offset=0., common_class_offset_invariant_contrasts_and_mixture_fits=True,
        supplied=["word widths", "counts", "alphabet", "retained run/page layout", "first-word omission"],
        predicted="Normalized complete word identities within shared vocabulary-class probabilities",
        source_census_pairs_runs_events=[46176, 7985, 123], forms=list(run.FORMS),
        new_mixture_parameters=40, EM_updates=12, component_pseudocount=1, reserve_page_weight=1000,
        reserve_minimum_words=200, reserve_minimum_events=6, new_vocabulary_offset_parameters=0,
        memory_retained_addresses=512, page_state_reset=True, run_word_context_reset=True,
        missing_source_passage_lengths_unclaimed=True, whole_word_donors_only=True,
        static_fitting_frequency_counts=True, frequency_query_updates=0,
        frequency_cells_degrees_occurrences_reported=True,
        primary="SUBSTITUTION_BASE on each form own unfamiliar cohort", primary_margin=.02,
        primary_minimum_words=150, primary_minimum_events=20,
        contrasts=[row[0] for row in run.CONTRASTS], panels=list(run.PANELS),
        full_margin=.01, other_margins=.02, companion_minimum_words=300, companion_minimum_events=25,
        group_resamples=2000, score_seed="2224100+100000*form+100*panel+contrast",
        paired_seed="2224900+100*companion+contrast", frequency_unfamiliar_BASE_identity=True,
        cross_corpus_numerical_ranking=False, new_generation_cohorts=0,
        independent_literal_counters_masks_memory_and_all_components=True,
        independent_class_kernel_and_MAP_estimator_reused=True,
        dense_first_target_forward_backward_checks=True,
        native_entrypoint_branches_qualified_with_source_guard=True, preparation_blocks=2,
        numerical_tolerance=1e-8, numerical_guard=1e-9,
        bounds=dict(seconds_per_phase=run.HARD_SECONDS, working_set_bytes=768*1024**2,
            main_bytes=run.MAIN_BYTES, table_bytes=run.TABLE_BYTES,
            compressed_input_bytes=32*1024**2, package_bytes=run.PACKAGE_BYTES, progress_bytes=5*1024**2),
        uncertainty="One repeatedly used edition, related forms, supplied widths/alphabet/layout, fixed fits and editorial source differences")
    run.write(run.REG, registration)
    print("REGISTERED", len(paths), "bindings, actual admissions0")


if __name__ == "__main__":
    main(sys.argv[1])
