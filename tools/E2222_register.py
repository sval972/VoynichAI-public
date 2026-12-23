"""Register the complete fixed-frequency comparison after full owned verification."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2222 as run


def main(directory):
    assert directory.startswith(run.OUT+"/owned/") and ".." not in directory
    qualification = directory+"/qualification.json"
    assert run.load(qualification)["status"] == "PASS"
    assert run.load(directory+"/independent_verification.json")["status"] == "PASS"
    small = run.load(run.OUT+"/preparation/final_small/qualification.json")
    assert small["status"] == "PASS" and small["native_entrypoint_branches"] == ["producer","auditor"]
    assert run.load(run.OUT+"/preparation/post_implementation_regressions.json")["tests"] == 84
    prep = "results/preparation/20261119_fitting_frequency"
    assert run.load(prep+"/math_qualification.json")["status"] == "PASS"
    assert run.load(prep+"/cost_forecast.json")["status"] == "ADMIT_COST"
    rehearsal = run.load(run.OUT+"/preparation/full_rehearsal_bindings.json")
    assert all(run.files.digest(ROOT/path) == expected for path,expected in rehearsal["bindings"].items())
    paths = set()
    for module in list(sys.modules.values()):
        filename = getattr(module,"__file__",None)
        if filename:
            path = Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix == ".py":
                paths.add(path.relative_to(ROOT).as_posix())
    for folder in (directory,run.OUT+"/preparation",prep):
        paths.update(path.relative_to(ROOT).as_posix()
                     for path in (ROOT/folder).rglob("*") if path.is_file())
    paths.update({run.PROTOCOL,"tools/E2222_verify.py","tools/E2222_register.py",
        "tools/E2222_rehearse.py","tools/E2222_qualify.py","tools/qualify_fitting_frequency.py",
        "tools/benchmark_fitting_frequency.py","experiments/20261119_FITTING_FREQUENCY_DECISION.md",
        "reports/E2222_MATH_AND_COST_READINESS.md","reports/E2222_READINESS_REPORT.md",
        "data/metadata/20261119_FITTING_FREQUENCY_E2221_source_history.json",
        "data/metadata/E2221_closure.json","data/metadata/E2221_launcher_recovery1.json",
        "data/metadata/folio_split.json","data/metadata/E005_development_folds.json",
        "tools/lookup_source_history.py"})
    assert not set(run.SOURCE)&paths
    registration = dict(id="E2222",status="FROZEN_READY",source=run.SOURCE,
        bindings={path:run.files.digest(ROOT/path) for path in sorted(paths)},
        qualification=qualification,native_passes=dict(producer=1,auditor=1),
        maximum_extra_technical_admissions_per_failed_phase=1,
        recovery="Separately documented frozen pure technical correction with original science and failures preserved",
        source_history="data/metadata/20261119_FITTING_FREQUENCY_E2221_source_history.json",
        manual_history="E2221 report/receipts/closure, pre-source launcher import bridge and strict TRAIN ancestry",
        literal_input_role="DERIVED_E2220_ALL_TRAIN_FRAMES",
        admission_role="DERIVED_E2221_ALL_TRAIN_FRAMES",
        actual_input_admissions_at_registration=0,protected_passes=0,
        old_input_table_generation_body_admissions=0,new_model="FREQUENCY",
        fixed_reference_models=list(run.previous.MODELS),fixed_reference_parameters=True,
        fixed_reference_scores_and_nineteen_cohort_numerics_preserved=True,
        new_reference_cohorts=0,old_generation_sidecar_admissions=0,
        supplied_conditions=["original counts","individual word widths","record/page layout","MS-first-word omission"],
        predicted=["all word signs","vocabulary class","recurrence and one-sign relatives"],
        original_base_parameters_changed=0,original_offsets_changed=0,original_stocks_changed=0,
        frequency_source="All complete word occurrences in the original three fitting folds",
        frequency_distribution="Count divided by all fitting occurrences at the supplied width",
        fixed_frequency_counts=True,frequency_query_updates=0,query_word_donor_cache=False,
        unfamiliar_density_equals_BASE=True,shared_actual_prefix_class_probabilities=True,
        added_mixture_rates=10,empirical_count_cells_and_conditional_degrees_reported=True,
        mixture_EM_steps=12,positive_component_pseudocount=1,
        reserve_group_weight=1000,reserve_minimum_words=200,reserve_minimum_groups=6,
        primary="FREQUENCY_SUBSTITUTION",score_contrasts=[row[0] for row in run.CONTRASTS],
        full_score_margin=.01,diagnostic_class_score_margin=.02,
        score_seed="2222100+100000*view+100*panel+contrast",group_resamples=2000,
        positive_requires_point_and_all_deletions_above_margin_and_lower_range_above_zero=True,
        new_generation_cohorts=19,
        generation_seed="222200000+100000*view+100*sorted_group+draw",
        joint_metrics=list(run.base.METRICS[1:]),joint_margins=list(run.base.MARGINS[1:]),
        joint_envelope_and_mean_error_rules=True,counts_widths_opportunities_exact=True,
        independent_all_fits_counts_forecasts_and_new_cohort_moments=True,
        independent_literal_replay="draw=sorted_group_index%19",
        reference_forecasts_and_original_assessments_rebuilt=True,
        fixed_reference_cohorts_link_original_E2221_verification=True,
        all_new_cohort_strings_and_numerics_compared_producer_auditor=True,
        native_entrypoint_branches_qualified_with_source_opening_guard=True,
        numerical_tolerance=1e-8,class_mass_guard=1e-9,preparation_blocks=2,
        bounds=dict(seconds_per_phase=2400,working_set_bytes=768*1024**2,
            main_bytes=24*1024**2,base_table_bytes=8*1024**2,
            sidecar_bytes=8*1024**2,package_bytes=128*1024**2),
        uncertainty="Adaptive TRAIN, correlated witnesses, uncertain typed units, supplied counts/widths/layout, fixed fits/cohorts and unequal retained statistics",
        new_raw_protected_images_external_original_dictionary_historical_admissions=0)
    run.write(run.REG,registration)
    print("REGISTERED",len(paths),"bindings, actual admissions0")


if __name__ == "__main__":
    main(sys.argv[1])
