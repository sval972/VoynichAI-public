"""Register a fully delivered vocabulary-history study without actual input reads."""
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2218 as run


def main(directory):
    assert directory.startswith(run.OUT+"/owned/") and ".." not in directory
    qualification=directory+"/qualification.json"
    assert run.load(qualification)["status"]=="PASS"
    assert run.load(directory+"/independent_verification.json")["status"]=="PASS"
    assert run.load(run.OUT+"/preparation/final/qualification.json")["status"]=="PASS"
    assert run.load(run.OUT+"/preparation/full_alphabet/qualification.json")["status"]=="PASS"
    assert run.load(run.OUT+"/preparation/regressions.json")["tests"]==84
    rehearsal=run.load(run.OUT+"/preparation/full_rehearsal_bindings.json")
    assert all(run.files.digest(ROOT/path)==expected for path,expected in rehearsal["bindings"].items())
    paths=set()
    for module in list(sys.modules.values()):
        filename=getattr(module,"__file__",None)
        if filename:
            path=Path(filename).resolve()
            if path.is_relative_to(ROOT) and path.suffix==".py":
                paths.add(path.relative_to(ROOT).as_posix())
    for folder in (directory,run.OUT+"/preparation","results/preparation/20261119_vocabulary_history"):
        paths.update(path.relative_to(ROOT).as_posix() for path in (ROOT/folder).rglob("*") if path.is_file())
    paths.update({run.PROTOCOL,"tools/E2218_verify.py","tools/E2218_qualify.py","tools/E2218_register.py",
        "tools/E2218_rehearse.py","tools/qualify_full_alphabet_stock.py","tools/qualify_stopped_word_stock.py",
        "tools/benchmark_vocabulary_history.py","experiments/20261119_VOCABULARY_HISTORY_DECISION.md",
        "reports/E2218_MATH_AND_COST_READINESS.md","reports/E2218_READINESS_REPORT.md",
        "data/metadata/20261119_EXPECTED_VOCAB_E2217_source_history.json","data/metadata/E2217_closure.json",
        "data/metadata/folio_split.json","data/metadata/E005_development_folds.json","tools/lookup_source_history.py"})
    assert not set(run.SOURCE)&paths
    registration=dict(id="E2218",status="FROZEN_READY",source=run.SOURCE,
        bindings={path:run.files.digest(ROOT/path) for path in sorted(paths)},qualification=qualification,
        native_passes=dict(producer=1,auditor=1),maximum_extra_technical_admissions_per_failed_phase=1,
        recovery="Separately documented/frozen pure technical correction preserving every scientific choice and original failure",
        literal_input_container_role="DERIVED_E2216_ALL_TRAIN_FRAMES",admission_role="DERIVED_E2217_ALL_TRAIN_FRAMES",
        original_table_reconstruction_sha256=run.TABLE_SHA,original_table_body_admissions=0,
        original_generation_sidecar_body_admissions=0,new_random_cohorts=0,
        source_history="data/metadata/20261119_EXPECTED_VOCAB_E2217_source_history.json",
        manual_history="E2217 report/closure, extensive strict TRAIN ancestry and original output readback",
        actual_native_input_admissions_at_registration=0,protected_passes=0,models=list(run.MODELS),
        primary="D=(O-T)-(T-G), all fixed laws and both witnesses",
        primary_margin=.02,primary_seeds=[2218000,2318000],model_seed_offset=100,group_resamples=2000,
        sampling_residual_margin=.005,sampling_seeds=[2218500,2318500],
        statistical_guard=1e-9,numerical_tolerance=1e-8,probability_domain_projection_limit=1e-9,
        all_probability_trace_values_independently_compared=True,all_prior_cohort_hashes_and_moments_required=True,
        supplied_conditions=["actual word widths","counts","record/page layout","MS-first-word omission"],
        fitted_parameter_changes=0,fitting_vocabulary_additions=0,preparation_blocks=2,
        uncertainty="Adaptive TRAIN, correlated witnesses, existing fits and nineteen histories only, refitting/selection/full cohort uncertainty omitted",
        prior_failed_joint_panel_preserved=True,source_numeric_results_declared_reused=True,
        initial_1800s_cost_park_preserved=True,final_2400s_cap_documented_before_full_owned_or_native=True,
        bounds=dict(seconds_per_phase=2400,working_set_bytes=768*1024**2,max_extent=512,main_bytes=12*1024**2,
                    tables_bytes=8*1024**2,sidecar_bytes=8*1024**2,package_bytes=256*1024**2),
        new_raw_images_external_protected_original_dictionary_admissions=0)
    run.write(run.REG,registration)
    print("REGISTERED",len(paths),"bindings, native admissions0")


if __name__=="__main__":
    main(sys.argv[1])
