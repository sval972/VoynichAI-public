"""Register the completely qualified pair-composition study before actual access."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2230 as run
from tools import E2230_rehearse as rehearsal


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
    assert not paths&set(run.SOURCE)
    run.write(run.REG,dict(id="E2230",status="FROZEN_READY",sources=run.SOURCE,
        bindings={path:run.files.digest(ROOT/path) for path in sorted(paths)},qualification=qualification,
        source_manifest=run.MANIFEST,source_role="DERIVED_E2228_TRAIN_PAIR_COMPOSITION",
        passes_per_file=dict(producer=1,auditor=1),original_source_files=90,
        maximum_extra_pure_technical_admissions_per_failed_unprotected_phase=1,
        maximum_output_only_zero_source_recovery=1,
        models=list(run.study.MODELS),primary_model="HURDLE_FRESH",original_cohorts=19,
        primary="positive bounded within-cell residual both witnesses after global width/class-pair standardization",
        margin=.002,numeric_guard=1e-9,comparison_tolerance=1e-8,
        resamples=2000,inference_seeds=dict(ZL_EVA=2230100,IT_EVA=2330100),
        all_groups_widths_and_cohorts_retained=True,new_fit_parameters=0,new_generations=0,
        missing_cell_conditional_rate_bounds=[0,1],new_class_definition=False,
        support=dict(groups=20,records=200,same_width_groups=20,observed_near_pairs=50),
        scope=dict(TRAIN_derived_only=True,protected=False,raw=False,image=False,external=False,
                   pre_E2228_original_bodies=False),
        adaptive_TRAIN=True,related_witnesses=True,pristine_confirmation=False,
        original_E2228_verdicts_regraded=False,
        limits=dict(seconds=run.HARD_SECONDS,memory_bytes=384*1024**2,main_bytes=run.MAIN_BYTES,
                    package_bytes=run.PACKAGE_BYTES,progress_bytes=2*1024**2),
        source_history_note="data/metadata/20261120_PAIR_CLASS_HISTORY_REVIEW_NOTE.json"))
    print(run.REG)


if __name__ == "__main__":
    main()
