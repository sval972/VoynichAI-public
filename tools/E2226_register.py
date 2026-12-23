"""Register complete qualified current-return calibration before actual intake."""
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2226 as run
from tools import E2226_rehearse as rehearsal


def main():
    directory=sys.argv[1]
    qualification=directory+'/qualification.json'
    proof=run.load(qualification)
    assert proof['status']=='PASS' and proof['conservative_max_seconds']<run.HARD_SECONDS
    assert run.load(directory+'/independent_verification.json')['status']=='PASS'
    old=run.load(run.OUT+'/preparation/full_rehearsal_bindings.json')['bindings']
    assert all(run.files.digest(ROOT/path)==expected for path,expected in old.items())
    paths=rehearsal.code_paths()|set(old)|{run.OUT+'/preparation/full_rehearsal_bindings.json'}
    paths.update(path.relative_to(ROOT).as_posix() for path in (ROOT/directory).rglob('*') if path.is_file())
    assert not set(run.SOURCE)&paths
    bindings={path:run.files.digest(ROOT/path) for path in sorted(paths)}
    run.write(run.REG,dict(id='E2226',status='FROZEN_READY',source=run.SOURCE,bindings=bindings,qualification=qualification,
        new_role='DERIVED_E2225_CURRENT_RECALL_NUMERIC_RECORDS',primary='Native matched observed-minus-EXACT cache-return probability',
        models=list(run.study.MODELS),views=list(run.study.VIEWS),margin=.01,numerical_guard=1e-9,tolerance=1e-8,
        exact_width=True,donor_occurrence_bins=[1,2,'atleast3'],mass_edges=[.001,.01,.1],edge_guard=1e-10,
        support=dict(per_cell_per_view=5,common_cells=6,targets=150,groups=10),support_rescue=False,
        fixed_inverse_cell_counts=True,bootstrap_draws=2000,maximum_candidate_draws=20000,
        all_group_deletions=True,shared_group_indices_within_corpus=True,seeds=[2226000,2226001],
        passes=dict(producer=1,auditor=1),maximum_extra_pure_technical_admissions_per_failed_phase=1,
        maximum_output_only_finalization_recovery=1,new_parameters=0,new_rates=0,new_generation_cohorts=0,
        source_spelling_frames_processed=False,old_input_raw_protected_image_external_table_generation_body_admissions=0,
        original_source_policy_identities_characters_folds_omissions_uncertainty_partials_and_closed_scopes_preserved=True,
        inherited_probability_masses_reused=True,independent_group_cell_statistics_bootstrap_reconstruction=True,
        actual_census=[1452,2877,9889,9453],owned_census_total=86101,numerical_cross_corpus_effect_contrast=False,
        limits=dict(seconds=300,memory_bytes=768*1024**2,main_bytes=run.MAIN_BYTES,package_bytes=run.PACKAGE_BYTES),
        history='Literal SHA UNKNOWN manually reconciled E2225 current report receipts closure and TRAIN/historical ancestry',
        adaptive_TRAIN=True,pristine_confirmation=False))
    print(run.REG+' '+str(len(bindings))+' bindings')


if __name__=='__main__':
    main()
