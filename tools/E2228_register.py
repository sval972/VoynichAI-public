"""Register the complete qualified TRAIN factorization before actual intake."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2228 as run
from tools import E2228_rehearse as rehearsal


def main():
    directory = sys.argv[1]
    qualification = directory+"/qualification.json"
    proof = run.load(qualification)
    assert proof["status"] == "PASS" and proof["conservative_max_seconds"] < run.HARD_SECONDS
    assert run.load(directory+"/independent_verification.json")["status"] == "PASS"
    binding_path = proof["rehearsal_bindings"]
    old = run.load(binding_path)["bindings"]
    assert all(run.files.digest(ROOT/path) == digest for path,digest in old.items())
    paths = rehearsal.code_paths() | set(old) | {binding_path}
    paths.update(path.relative_to(ROOT).as_posix() for path in (ROOT/directory).rglob("*") if path.is_file())
    assert not paths & set(run.SOURCE)
    bindings = {path:run.files.digest(ROOT/path) for path in sorted(paths)}
    run.write(run.REG,dict(
        id="E2228",status="FROZEN_READY",sources=run.SOURCE,bindings=bindings,qualification=qualification,
        source_role="DERIVED_E2225_NATIVE_TRAIN_FRAMES_AND_MODEL_DEFINITIONS",
        passes_per_file=dict(producer=1,auditor=1),maximum_extra_pure_technical_admissions_per_failed_TRAIN_phase=1,
        maximum_output_only_zero_source_recovery=1,models=list(run.study.MODELS),
        generators=list(run.study.GENERATORS),generation_cohorts=19,
        primary="HURDLE_SUBSTITUTION_IDENTITY minus SUBSTITUTION unfamiliar word log forecast",
        primary_requirement="POSITIVE in both witnesses with .02 margin",
        predictive_retention_requirement="HURDLE_SUBSTITUTION_IDENTITY minus BASE full forecast POSITIVE both .01",
        full_SUBSTITUTION_comparison_always_reported=True,
        parameters=dict(new_event_intercepts=20,slope=1,pseudo_events_per_class=2,pseudo_weight_each=1.,
                        weight="1/all retained reserve words per physical group",
                        original_prior_stock_vocabulary_offset_and_mixture_weight_changes=0),
        support=dict(reserve_words=200,reserve_groups=6,forecast_words=150,forecast_groups=20,
                     joint_records=200,joint_groups=20),
        scope=dict(TRAIN_only=True,raw=False,protected=False,external=False,
                   old_original_input_table_and_generation_bodies=False),
        adaptive_TRAIN=True,pristine_confirmation=False,original_characters_uncertainty_omissions_folds_and_witnesses_preserved=True,
        all_reserve_fits_before_held_forecasts=True,own_generated_history=True,old_unfamiliar_density_checks=True,
        limits=dict(seconds=run.HARD_SECONDS,memory_bytes=768*1024**2,main_bytes=run.MAIN_BYTES,
                    model_bytes=run.TABLE_BYTES,generation_bytes=run.GENERATION_BYTES,
                    package_bytes=run.PACKAGE_BYTES,progress_bytes=5*1024**2),
        source_history_note="data/metadata/20261120_RETURN_HURDLE_HISTORY_REVIEW_NOTE.json",
        preselected_before_protected_transport="experiments/20261120_POST_RECALL_TRANSPORT_PRESELECTED_TRAIN.md",
        numeric_guard=1e-9,comparison_tolerance=1e-8,
        primary_inference_seed=2228100,generation_seed=222800000))
    print(run.REG+" "+str(len(bindings))+" bindings")


if __name__ == "__main__":
    main()
