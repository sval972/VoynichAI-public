"""Register the qualified exact page-inventory study before actual access."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2231 as run
from tools import E2231_rehearse as rehearsal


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
    run.write(run.REG,dict(id="E2231",status="FROZEN_READY",sources=run.SOURCE,
        bindings={path:run.files.digest(ROOT/path) for path in sorted(paths)},qualification=qualification,
        source_role="DERIVED_E2230_TRAIN_PAGE_INVENTORY",passes_per_file=dict(producer=1,auditor=1),
        maximum_extra_pure_technical_admissions_per_failed_unprotected_phase=1,
        maximum_output_only_zero_source_recovery=1,
        primary="page-inventory minus record-association contribution to HURDLE_FRESH raw near-pair gap",
        models=list(run.study.MODELS),primary_model="HURDLE_FRESH",original_cohorts=19,
        reference="exact uniform occurrence allocation within retained-page by original word width",
        complete_target_word_identities_and_counts_supplied=True,
        rational_conservation="INVENTORY_PLUS_ASSOCIATION_EQUALS_RAW_GAP",
        new_fit_parameters=0,new_generations=0,new_units_classes_or_subgroups=False,
        support=dict(groups=20,records=200,observed_near_pairs=50),
        margin=.002,numeric_guard=1e-9,comparison_tolerance=1e-8,resamples=2000,
        resampler="qualified E2211 PCG64 linear group estimate",
        inference_seeds=dict(ZL_EVA=2231100,IT_EVA=2331100),
        all_groups_widths_pages_cohorts_and_policies_preserved=True,
        original_generator_and_parent_verdicts_regraded=False,
        adaptive_TRAIN=True,related_readings=True,pristine_confirmation=False,
        raw_protected_image_external_or_old_parent_body_admissions=False,
        limits=dict(seconds=run.HARD_SECONDS,memory_bytes=384*1024**2,
                    main_bytes=run.MAIN_BYTES,package_bytes=run.PACKAGE_BYTES,progress_bytes=2*1024**2),
        source_history_note="data/metadata/20261120_PAGE_BAG_HISTORY_REVIEW_NOTE.json"))
    print(run.REG)


if __name__ == "__main__":
    main()
