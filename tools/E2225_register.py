"""Bind qualified recall decomposition before one native and readable source pass."""
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2225 as run
from tools import E2225_rehearse as rehearsal


def main():
    directory=sys.argv[1]
    qualification=directory+'/qualification.json'
    assert run.load(qualification)['status']=='PASS'
    assert run.load(directory+'/independent_verification.json')['status']=='PASS'
    old=run.load(run.OUT+'/preparation/full_rehearsal_bindings.json')['bindings']
    assert all(run.files.digest(ROOT/path)==expected for path,expected in old.items())
    paths=rehearsal.code_paths()|set(old)
    paths.update(path.relative_to(ROOT).as_posix() for path in (ROOT/directory).rglob('*') if path.is_file())
    paths.update({'data/metadata/20261120_RECALL_DECOMPOSITION_E2223_source_history.json',
        'data/metadata/20261120_RECALL_DECOMPOSITION_E2224_source_history.json'})
    inputs={path for sources in run.SOURCE.values() for path in sources}
    assert not paths&inputs
    bindings={path:run.files.digest(ROOT/path) for path in sorted(paths)}
    run.write(run.REG,dict(id='E2225',status='FROZEN_READY',source=run.SOURCE,bindings=bindings,
        qualification=qualification,primary='SUBSTITUTION EVENT_MINUS_IDENTITY each native witness',
        support=dict(words=150,groups=20),margin=.02,guard=1e-9,tolerance=1e-8,
        fields=list(run.study.FIELDS),models=list(run.study.MODELS),group_resamples=2000,
        all_single_group_deletions=True,common_unfamiliar_denominator=True,
        memory_retained_addresses=512,source_passes_per_corpus=dict(producer=1,auditor=1),
        original_source_table_generation_protected_image_admissions=0,
        maximum_extra_pure_technical_admissions_per_failed_phase=1,
        maximum_output_only_finalization_recovery=1,new_model_parameters=0,new_rate_searches=0,
        original_rates_reconstructed_native=True,historical_rates_reused=True,common_class_offset=0.,
        original_TOTAL_identity_checks=True,unknown_class_FREQUENCY_EQUALS_BASE=True,
        limits=dict(seconds_per_combined_phase=run.HARD_SECONDS,memory_bytes=768*1024**2,
            main_bytes=run.MAIN_BYTES,table_bytes=run.TABLE_BYTES,package_bytes=run.PACKAGE_BYTES),
        independent_prior_tables=20,native_rate_fits_rebuilt=10,
        literal_memory_all_unknown_targets=True,literal_edge_mass_at_most_three_per_page=True,
        class_kernel_and_MAP_estimator_reused=True,extensive_adaptive_TRAIN=True,
        pristine_confirmation=False,numerical_cross_corpus_ranking=False,
        manual_history='E2223/E2224 authored reports receipts closures and TRAIN/historical ancestry; bounded history UNKNOWN proves no independence'))
    print(run.REG+' '+str(len(bindings))+' bindings')


if __name__=='__main__':
    main()
