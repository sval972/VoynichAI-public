"""Register a completely delivered conditional-spelling study without native input."""
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2217 as run


def main(directory):
    assert directory.startswith(run.OUT+"/owned/") and ".." not in directory
    qualification=directory+"/qualification.json"
    assert run.load(qualification)["status"]=="PASS"
    assert run.load(directory+"/independent_verification.json")["status"]=="PASS"
    assert run.load(run.OUT+"/preparation/final/qualification.json")["status"]=="PASS"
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
    for folder in (directory,run.OUT+"/preparation","results/preparation/20261119_fixed_width_words"):
        paths.update(path.relative_to(ROOT).as_posix() for path in (ROOT/folder).rglob("*") if path.is_file())
    paths.update({run.PROTOCOL,"tools/E2217_verify.py","tools/E2217_qualify.py","tools/E2217_register.py",
        "tools/E2217_rehearse.py","tools/qualify_fixed_width_words.py","tools/benchmark_fixed_width_words.py",
        "experiments/20261119_FIXED_WIDTH_SPELLING_DECISION.md",
        "reports/E2217_MATH_AND_COST_READINESS.md","reports/E2217_READINESS_REPORT.md",
        "reports/RESEARCH_REVIEW_20261119_WIDTHS_AND_SPELLING.md",
        "data/metadata/20261119_FIXED_WIDTH_E2216_source_history.json","data/metadata/E2216_closure.json",
        "data/metadata/folio_split.json","data/metadata/E005_development_folds.json","tools/lookup_source_history.py"})
    assert not set(run.SOURCE)&paths
    registration=dict(id="E2217",status="FROZEN_READY",source=run.SOURCE,
        bindings={path:run.files.digest(ROOT/path) for path in sorted(paths)},qualification=qualification,
        native_passes=dict(producer=1,auditor=1),maximum_extra_technical_admissions_per_failed_phase=1,
        recovery="Separately documented/frozen pure technical correction preserving every scientific decision and original failure",
        literal_input_container_role="DERIVED_E2215_ALL_TRAIN_FRAMES",admission_role="DERIVED_E2216_ALL_TRAIN_FRAMES",
        original_table_reconstruction_sha256=run.TABLE_SHA,original_table_body_admissions=0,
        source_history="data/metadata/20261119_FIXED_WIDTH_E2216_source_history.json",
        manual_history="E2216 report/closure and extensive strict TRAIN ancestry/output readback",
        actual_native_input_admissions_at_registration=0,protected_passes=0,models=list(run.MODELS),
        primary="Four spelling generation checks must pass in both witnesses at original supplied widths",
        primary_metrics=list(run.base.METRICS[1:]),primary_margins=list(run.base.MARGINS[1:]),
        supplied_count_row_is_integrity=True,individual_query_widths_supplied=True,original_COPY_fit_reused=True,
        fitted_parameter_changes=0,original_forecast_contrast_diagnostic_only=True,
        diagnostic_margin=.02,diagnostic_seeds=[2217000,2317000],group_resamples=2000,
        statistical_guard=1e-9,numerical_tolerance=1e-8,preparation_blocks=2,
        uncertainty="Adaptive TRAIN, correlated witnesses, fixed fits/19 draws, refitting/selection/full Monte Carlo omitted",
        source_numeric_results_declared_reused=True,
        bounds=dict(seconds_per_phase=900,working_set_bytes=768*1024**2,max_extent=512,main_bytes=12*1024**2,
                    tables_bytes=8*1024**2,sidecar_bytes=8*1024**2,package_bytes=256*1024**2),
        new_raw_images_external_protected_original_dictionary_admissions=0)
    run.write(run.REG,registration)
    print("REGISTERED",len(paths),"bindings, native admissions0")


if __name__=="__main__":
    main(sys.argv[1])
