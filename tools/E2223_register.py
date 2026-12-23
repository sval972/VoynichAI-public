"""Bind the qualified coupled-extent packet before actual source admission."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2223 as run


def main(directory):
    assert directory.startswith(run.OUT+"/owned/") and ".." not in directory
    qualification = directory+"/qualification.json"
    assert run.load(qualification)["status"] == "PASS"
    assert run.load(directory+"/independent_verification.json")["status"] == "PASS"
    small = run.load(run.OUT+"/preparation/final_small/qualification.json")
    assert small["status"] == "PASS" and small["native_entrypoint_branches"] == ["producer", "auditor"]
    assert run.load(run.OUT+"/preparation/post_implementation_regressions.json")["tests"] == 84
    prep = "results/preparation/20261119_coupled_extent"
    for name in ("math_qualification", "study_qualification", "performance_qualification"):
        assert run.load(prep+"/"+name+".json")["status"] == "PASS"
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
    paths.update({run.PROTOCOL, "tools/E2223_verify.py", "tools/E2223_register.py",
        "tools/E2223_rehearse.py", "tools/E2223_qualify.py", "tools/qualify_coupled_extent.py",
        "tools/qualify_coupled_extent_study.py", "tools/qualify_coupled_extent_performance.py",
        "tools/benchmark_coupled_extent.py", "experiments/20261119_COUPLED_EXTENT_DECISION.md",
        "reports/E2223_MATH_AND_COST_READINESS.md", "reports/E2223_READINESS_REPORT.md",
        "reports/RESEARCH_REVIEW_20261119_COUPLED_EXTENT.md",
        "data/metadata/20261119_COUPLED_EXTENT_E2222_source_history.json",
        "data/metadata/E2222_closure.json", "data/metadata/folio_split.json",
        "data/metadata/E005_development_folds.json", "tools/lookup_source_history.py"})
    assert not set(run.SOURCE)&paths
    registration = dict(id="E2223", status="FROZEN_READY", source=run.SOURCE,
        bindings={path:run.files.digest(ROOT/path) for path in sorted(paths)}, qualification=qualification,
        native_passes=dict(producer=1, auditor=1), maximum_extra_technical_admissions_per_failed_phase=1,
        recovery="Separately documented pure technical correction with original science and failures preserved",
        source_history="data/metadata/20261119_COUPLED_EXTENT_E2222_source_history.json",
        manual_history="E2222 report/receipts/closure/current readback and strict TRAIN ancestry",
        literal_input_role="DERIVED_E2221_ALL_TRAIN_FRAMES", admission_role="DERIVED_E2222_ALL_TRAIN_FRAMES",
        actual_input_admissions_at_registration=0, protected_passes=0,
        old_input_table_generation_body_admissions=0, models=list(run.MODELS),
        supplied_conditions=["literal retained record N", "record/page layout", "MS-first-word omission"],
        predicted=["spaces", "word counts", "individual widths", "all signs", "vocabulary class", "word relationships"],
        original_base_parameters_changed=0, original_conditional_offsets_changed=0, original_stocks_changed=0,
        global_parameters=10, fitting="Original next-fold reserve, equal1/groupwordcount event weights",
        reserve_minimum_words=200, reserve_minimum_groups=6,
        global_events_before_target_width=True, finite_identifiable_fit_required=True,
        primary_contrasts=[row[0] for row in run.CONTRASTS], full_score_margin=.005,
        full_score_denominator="literal codepoints including predicted spaces", diagnostic_class_margin=.02,
        score_seed="2223100+100000*view+100*panel+contrast", group_resamples=2000,
        native_generation_cohorts=19, full_shape_owned_cohorts=3, small_pipeline_cohorts=19,
        generation_seed="222300000+1000000*view+10000*sorted_group+100*model+draw",
        joint_metrics=list(run.base.METRICS), joint_margins=list(run.base.MARGINS),
        joint_requires_envelope_and_mean_error=True, generated_pair_opportunities_recomputed=True,
        supplied_N_exact=True, observed_counts_widths_unavailable_to_generator=True,
        independent_all_fits_events_forecasts_and_cohort_moments=True,
        independent_selected_replay="draw=sorted_group_index%cohort_count for each model",
        independent_offset_optimizer_reused=True, all_new_strings_compared=True,
        native_entrypoint_branches_qualified_with_source_guard=True,
        numerical_tolerance=1e-8, preparation_blocks=2,
        bounds=dict(seconds_per_phase=run.HARD_SECONDS, working_set_bytes=768*1024**2,
            main_bytes=24*1024**2, base_table_bytes=8*1024**2, sidecar_bytes=8*1024**2,
            progress_bytes=5*1024**2, package_bytes=128*1024**2),
        uncertainty="Adaptive TRAIN, correlated witnesses, uncertain units, supplied N/layout and fixed fits/cohorts",
        new_raw_protected_images_external_original_dictionary_historical_admissions=0)
    run.write(run.REG, registration)
    print("REGISTERED", len(paths), "bindings, actual admissions0")


if __name__ == "__main__":
    main(sys.argv[1])
