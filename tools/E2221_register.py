"""Register the complete shared-vocabulary mechanism comparison after owned delivery."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2221 as run


def main(directory):
    assert directory.startswith(run.OUT+"/owned/") and ".." not in directory
    qualification = directory+"/qualification.json"
    assert run.load(qualification)["status"] == "PASS"
    assert run.load(directory+"/independent_verification.json")["status"] == "PASS"
    prep = "results/preparation/20261119_shared_vocabulary_reuse"
    assert run.load(prep+"/math_qualification.json")["status"] == "PASS"
    assert run.load(prep+"/cost_forecast.json")["status"] == "PARK_COST"
    assert run.load(prep+"/resource_decision.json")["status"] == "ADMIT_3000_SECONDS"
    assert run.load(run.OUT+"/preparation/final_small/qualification.json")["status"] == "PASS"
    assert run.load(run.OUT+"/preparation/final_regressions.json")["tests"] == 84
    rehearsal = run.load(run.OUT+"/preparation/full_rehearsal_bindings.json")
    assert all(run.files.digest(ROOT/path) == expected for path,expected in rehearsal["bindings"].items())
    paths = set()
    for module in list(sys.modules.values()):
        filename = getattr(module, "__file__", None)
        if filename:
            path = Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix == ".py":
                paths.add(path.relative_to(ROOT).as_posix())
    for folder in (directory,run.OUT+"/preparation",prep):
        paths.update(path.relative_to(ROOT).as_posix()
                     for path in (ROOT/folder).rglob("*") if path.is_file())
    paths.update({run.PROTOCOL,"tools/E2221_verify.py","tools/E2221_register.py",
        "tools/E2221_rehearse.py","tools/E2221_qualify.py",
        "tools/qualify_shared_vocabulary_reuse.py","tools/benchmark_shared_vocabulary_reuse.py",
        "experiments/20261119_SHARED_VOCABULARY_REUSE_DECISION.md",
        "reports/E2221_MATH_AND_COST_READINESS.md","reports/E2221_READINESS_REPORT.md",
        "experiments/20261119_CYCLE7_SIX_BLOCK_REVIEW.md",
        "data/metadata/20261119_CLASS_MATCHED_REUSE_E2220_source_history.json",
        "data/metadata/E2220_closure.json","data/metadata/folio_split.json",
        "data/metadata/E005_development_folds.json","tools/lookup_source_history.py"})
    assert not set(run.SOURCE)&paths
    registration = dict(id="E2221",status="FROZEN_READY",source=run.SOURCE,
        bindings={path:run.files.digest(ROOT/path) for path in sorted(paths)},
        qualification=qualification,native_passes=dict(producer=1,auditor=1),
        maximum_extra_technical_admissions_per_failed_phase=1,
        recovery="Separately documented frozen pure technical correction, original science and failures preserved",
        source_history="data/metadata/20261119_CLASS_MATCHED_REUSE_E2220_source_history.json",
        manual_history="E2220 report/receipt/closure, current-output readback and strict TRAIN ancestry",
        literal_input_role="DERIVED_E2218_ALL_TRAIN_FRAMES",
        admission_role="DERIVED_E2220_ALL_TRAIN_FRAMES",
        actual_input_admissions_at_registration=0,protected_passes=0,
        old_input_table_generation_body_admissions=0,
        models=list(run.MODELS),component_indices=["FRESH","SUBSTITUTION","EXACT"],
        supplied_conditions=["original counts","individual word widths","record/page layout","MS-first-word omission"],
        predicted=["all word signs","vocabulary class","recurrence and one-sign relatives"],
        original_base_parameters_changed=0,original_offsets_changed=0,
        original_stocks_changed=0,query_refits=0,class_specific_rate_vectors=0,
        shared_actual_prefix_class_probabilities=True,literal_address_budget=512,
        complete_word_occurrence_donors=True,virtual_EOS_uses_address=False,
        one_changed_codepoint=True,insertion_deletion=False,
        replacement_law="Current FRESH EOS-conditioned different sign at donor prefix and remaining width",
        fallback="Fresh spelling conditional on the generated class when selected class channel is empty",
        fit_parameters=30,mixture_EM_steps=12,positive_component_pseudocount=1,
        reserve_group_weight=1000,reserve_minimum_words=200,reserve_minimum_groups=6,
        whole_word_score_contrasts=[row[0] for row in run.CONTRASTS],
        primary_full_score_margin=.01,diagnostic_class_score_margin=.02,
        score_seed="2221100+100000*view+100*panel+contrast",group_resamples=2000,
        positive_requires_point_and_all_deletions_above_margin_and_lower_range_above_zero=True,
        generation_cohorts=19,
        generation_seed="222100000+100000*view+1000*sorted_group+100*model+draw",
        joint_metrics=list(run.base.METRICS[1:]),joint_margins=list(run.base.MARGINS[1:]),
        joint_envelope_and_mean_error_rules=True,counts_widths_opportunities_exact=True,
        independent_all_fits_forecasts_and_cohort_moments=True,
        independent_literal_replay="draw=(sorted_group_index+model_index)%19",
        all_cohort_strings_and_numerics_compared_producer_auditor=True,
        numerical_tolerance=1e-8,class_mass_guard=1e-9,
        preparation_blocks=2,original_cost_result="PARK_COST at2400seconds",
        resource_decision="Pre-registration3000second cap with unchanged science",
        bounds=dict(seconds_per_phase=3000,working_set_bytes=768*1024**2,
            main_bytes=24*1024**2,base_table_bytes=8*1024**2,
            sidecar_bytes=8*1024**2,package_bytes=128*1024**2),
        uncertainty="Adaptive TRAIN, correlated witnesses, uncertain typed units, supplied widths/counts/layout, fixed fits and cohorts",
        new_raw_protected_images_external_original_dictionary_historical_admissions=0)
    run.write(run.REG,registration)
    print("REGISTERED",len(paths),"bindings, actual admissions0")


if __name__ == "__main__":
    main(sys.argv[1])
