"""Register complete vocabulary calibration after full source-free delivery."""
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2220 as run


def main(directory):
    assert directory.startswith(run.OUT+"/owned/") and ".." not in directory
    qualification=directory+"/qualification.json"
    assert run.load(qualification)["status"]=="PASS"
    assert run.load(directory+"/independent_verification.json")["status"]=="PASS"
    assert run.load(run.OUT+"/preparation/final_small/qualification.json")["status"]=="PASS"
    assert run.load(run.OUT+"/preparation/independent_small.json")["status"]=="PASS"
    assert run.load(run.OUT+"/preparation/final_regressions.json")["tests"]==84
    preparation="results/preparation/20261119_vocabulary_calibration"
    assert run.load(preparation+"/math_qualification.json")["status"]=="PASS"
    assert run.load(preparation+"/cost_forecast.json")["status"]=="ADMIT_COST"
    rehearsal=run.load(run.OUT+"/preparation/full_rehearsal_bindings.json")
    assert all(run.files.digest(ROOT/path)==expected for path,expected in rehearsal["bindings"].items())
    paths=set()
    for module in list(sys.modules.values()):
        filename=getattr(module,"__file__",None)
        if filename:
            path=Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix==".py":
                paths.add(path.relative_to(ROOT).as_posix())
    for folder in (directory,run.OUT+"/preparation",preparation):
        paths.update(path.relative_to(ROOT).as_posix() for path in (ROOT/folder).rglob("*") if path.is_file())
    paths.update({run.PROTOCOL,"tools/E2220_verify.py","tools/E2220_register.py",
        "tools/E2220_rehearse.py","tools/E2220_qualify.py","tools/E2220_verify_qualify.py",
        "experiments/E2220_GENERATED_EXPECTATION_ADDENDUM.md",
        "experiments/20261119_VOCABULARY_CALIBRATION_DECISION.md",
        "reports/E2220_MATH_AND_COST_READINESS.md","reports/E2220_READINESS_REPORT.md",
        "data/metadata/20261119_VOCABULARY_CALIBRATION_E2218_source_history.json",
        "data/metadata/E2218_closure.json","data/metadata/folio_split.json",
        "data/metadata/E005_development_folds.json","tools/lookup_source_history.py"})
    assert not set(run.SOURCE)&paths
    registration=dict(id="E2220",status="FROZEN_READY",source=run.SOURCE,
        bindings={path:run.files.digest(ROOT/path) for path in sorted(paths)},
        qualification=qualification,native_passes=dict(producer=1,auditor=1),
        maximum_extra_technical_admissions_per_failed_phase=1,
        recovery="Separately documented/frozen pure technical correction with original science/sources/seeds/failures preserved",
        source_history="data/metadata/20261119_VOCABULARY_CALIBRATION_E2218_source_history.json",
        manual_history="E2218 report/receipt/closure, strict TRAIN ancestry and current-output readback",
        literal_input_role="DERIVED_E2217_ALL_TRAIN_FRAMES",admission_role="DERIVED_E2218_ALL_TRAIN_FRAMES",
        actual_input_admissions_at_registration=0,protected_passes=0,
        old_input_table_and_generation_body_admissions=0,
        models=["CALIBRATED"],fixed_reference_laws=["FRESH","COPY"],
        calibration="One reserve-group-weighted unpenalized log-odds offset per original held fit/view",
        reserve_minimum_words=200,reserve_minimum_groups=6,
        finite_identifiable_offset_required=True,offset_parameters=10,
        bracket_expansions=20,bisection_iterations=80,
        base_parameter_changes=0,fitting_vocabulary_additions=0,
        original_native_table_reconstruction_sha256=run.previous.TABLE_SHA,
        calibration_query_refits=0,parameter_grids=0,offset_substitution=0,
        supplied_conditions=["original counts","individual word widths","record/page layout","MS-first-word omission"],
        predicted=["all word characters","fitting-unfamiliar status","recurrence and one-sign relatives"],
        generation_cohorts=19,generation_seed="222000000+100000*view+100*sorted_group+draw",
        exact_width_and_opportunity_integrity=True,
        primary="Transported unfamiliar calibration followed by the four fixed E2217 joint spelling checks",
        metrics=list(run.base.METRICS[1:]),margins=list(run.base.MARGINS[1:]),
        original_envelope_and_mean_error_rules=True,
        score_diagnostics_margin=.005,score_seeds=[2220100,2320100],
        score_panel_seed_offset=100,group_resamples=2000,
        numerical_tolerance=1e-8,class_mass_guard=1e-9,
        rejection_dispatch_attempts=128,exact_positive_complement_fallback=True,
        rejected_proposals_observed=False,
        generated_expected_unfamiliar_sums_retained=True,
        O_T_G_R_decomposition="Descriptive only, no additional primary or inference threshold",
        original_probe_versions_recorded=True,all_prior_reference_panels_preserved=True,
        uncertainty="Adaptive TRAIN, correlated witnesses, uncertain units, supplied widths/counts/layout, fixed-fit/cohort summaries",
        preparation_blocks=2,bounds=dict(seconds_per_phase=2400,working_set_bytes=768*1024**2,
            main_bytes=24*1024**2,base_tables_bytes=8*1024**2,sidecar_bytes=8*1024**2,
            package_bytes=128*1024**2),
        new_raw_protected_images_external_original_dictionary_historical_admissions=0)
    run.write(run.REG,registration)
    print("REGISTERED",len(paths),"bindings, actual admissions0")


if __name__=="__main__":
    main(sys.argv[1])
