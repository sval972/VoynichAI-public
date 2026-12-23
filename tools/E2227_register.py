"""Freeze qualified models, scope and analysis before any actual admission."""
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2227 as run
from tools import E2227_rehearse as rehearsal


def main():
    directory=sys.argv[1]
    qualification=directory+'/qualification.json'
    proof=run.load(qualification)
    assert proof['status']=='PASS' and proof['conservative_max_seconds']<run.HARD_SECONDS
    assert run.load(directory+'/independent_verification.json')['status']=='PASS'
    old=run.load(run.OUT+'/preparation/full_rehearsal_bindings.json')['bindings']
    assert all(run.files.digest(ROOT/path)==digest for path,digest in old.items())
    paths=rehearsal.code_paths()|set(old)|{run.OUT+'/preparation/full_rehearsal_bindings.json'}
    paths.update(path.relative_to(ROOT).as_posix() for path in (ROOT/directory).rglob('*') if path.is_file())
    grant=run.load(run.GRANT)
    assert not paths&(set(run.TRAIN_SOURCES)|set(grant['sources']))
    bindings={path:run.files.digest(ROOT/path) for path in sorted(paths)}
    reg=dict(id='E2227',status='FROZEN_READY',projection=run.PACKET,role=run.TAG,
        sources=grant['sources'],groups=grant['groups'],pages=grant['pages'],train_sources=run.TRAIN_SOURCES,
        passes_per_file=dict(producer=1,auditor=1),train_passes_per_file=dict(producer=1,auditor=1),
        bindings=bindings,qualification=qualification,models=list(run.study.MODELS),panels=list(run.study.PANELS),
        candidate_cells=[list(key) for key in run.study.CELLS],only_support_loss_allowed=True,
        margin=.01,guard=1e-9,mass_edge_guard=1e-10,
        support=dict(each_cell_each_panel=5,common_cells=6,targets=150,groups=10),
        primary='All ten frozen EXACT residuals observed-minus-predicted return are negative',
        all_grant_groups_resampled_together=True,draws=2000,maximum_candidates=20000,seed=2227000,
        all_group_deletions=True,inverse_cell_counts_fixed=True,new_fits=0,new_rates=0,new_generations=0,
        pristine_confirmation=False,independent_confirmation=False,
        prior_exposure_and_old_closed_scopes_preserved=True,
        parameters_sealed_before_either_query=True,auditor_matches_seal_before_query=True,
        after_any_protected_failure_remaining_protected_passes_retired=True,protected_retry=False,
        maximum_pre_protected_TRAIN_only_technical_recovery=1,maximum_output_only_zero_source_recovery=1,
        limits=dict(seconds=run.HARD_SECONDS,memory_bytes=768*1024**2,main_bytes=run.MAIN_BYTES,
            seal_bytes=run.SEAL_BYTES,package_bytes=run.PACKAGE_BYTES,progress_bytes=2*1024**2),
        source_history_manual_note='data/metadata/20261120_RECALL_TRANSPORT_HISTORY_REVIEW_NOTE.json')
    run.write(run.REG,reg)
    auth=dict(status='APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY',not_a_new_human_reply=True,
        human_instruction=grant['human_instruction'],question_item_id=grant['question_item_id'],
        sources=grant['sources'],groups=grant['groups'],pages=grant['pages'],
        passes_per_file=dict(producer=1,auditor=1),role=run.TAG,projection=run.PACKET)
    for path,key in ((run.REG,'registration_sha256'),(run.GRANT,'standing_grant_sha256'),
        (run.CODE,'code_sha256'),(run.PROTOCOL,'protocol_sha256'),(run.NEXT,'preselected_train_sha256')):
        auth[key]=run.files.digest(ROOT/path)
    run.write(run.AUTH,auth)
    run.custody.scope.check_scope(reg,grant,auth)
    print(run.REG+' '+str(len(bindings))+' bindings')


if __name__=='__main__':
    main()
