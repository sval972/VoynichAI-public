"""Register only after full owned delivery and independent qualification pass."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2233 as run
from tools import E2233_rehearse as rehearsal


def main():
    directory = sys.argv[1]
    proof = run.load(directory+'/qualification.json')
    assert proof['status'] == 'PASS' and proof['conservative_max_seconds'] < run.HARD_SECONDS
    assert run.load(directory+'/independent_verification.json')['status'] == 'PASS'
    prior = run.load(proof['rehearsal_bindings'])['bindings']
    assert all(run.files.digest(ROOT/path) == digest for path,digest in prior.items())
    paths = rehearsal.code_paths() | set(prior) | {proof['rehearsal_bindings']}
    paths.update(p.relative_to(ROOT).as_posix() for p in (ROOT/directory).rglob('*') if p.is_file())
    assert not paths & set(run.SOURCE)
    run.write(run.REG,dict(id='E2233',status='FROZEN_READY',sources=run.SOURCE,
        bindings={p:run.files.digest(ROOT/p) for p in sorted(paths)},qualification=directory+'/qualification.json',
        passes_per_file=dict(producer=1,auditor=1),
        maximum_extra_pure_technical_admissions_per_failed_unprotected_phase=1,
        maximum_output_only_zero_source_recovery=1,source_role='DERIVED_TRAIN_COUNT_EXTENT_WIDTH_COMPARISON',
        primary='PAGE_UPDATED minus FITTING complete-record conditional K/N log probability',
        models=list(run.study.MODELS),new_fits=0,original_parameters_changed=False,
        actual_individual_widths_supplied=False,actual_record_count_and_extent_supplied=True,
        current_profile_frozen_for_lookahead=True,global_adaptive_conditional_claim=False,
        forecast_margin=.005,forecast_unit='BITS_PER_ORIGINAL_CODEPOINT_INCLUDING_INTERNAL_SPACES',
        guard=1e-9,comparison_tolerance=1e-8,resamples=2000,cohorts=19,
        generation_metrics=list(run.study.base.METRICS),generation_margins=list(run.study.base.MARGINS),
        opportunity_standardized_near_required='EQUIVALENT_BOTH_VIEWS',standardized_margin=.002,
        standardized_missing_generated_cell_rate_bounds=[0,1],old_verdicts_regraded=False,
        adaptive_TRAIN=True,related_readings=True,pristine_confirmation=False,
        protected_raw_images_external_old_ancestor_source_admissions=False,
        limits=dict(seconds=run.HARD_SECONDS,memory_bytes=run.MEMORY_BYTES,main_bytes=run.MAIN_BYTES,
            models_bytes=run.TABLE_BYTES,generation_bytes=run.GENERATION_BYTES,package_bytes=run.PACKAGE_BYTES,
            progress_bytes=5*1024**2),source_history_note='data/metadata/20261120_KN_WIDTH_HISTORY_REVIEW_NOTE.json'))
    print(run.REG)


if __name__ == '__main__':
    main()
