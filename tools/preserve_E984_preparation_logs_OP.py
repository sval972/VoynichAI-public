from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
paths=['logs/storage_resume_2026_10_03/OP_E984_stage_preparation_v1.log','logs/storage_resume_2026_10_03/OP_E984_stage_preparation_v1_guard.json'];g=read(paths[1]);assert g['worker_returncode']==0
r=read('data/metadata/E984_owned_expectation_revision.json');assert all(not(R/p).exists()for p in r['conditional_original_missing_paths'])
write('data/metadata/E984_preparation_log_preservation_note.json',dict(utc=now(),bindings={p:sha(p)for p in paths},original_completed_stage_preparation_before_prospective_manifest_revision=True,found_untracked_during_post_checkpoint_review=True,all_original_bytes_remained_local=True,original_seals_protocols_results_and_conditional_absences_unchanged=True,no_original_qualification_v1_or_source_stage_backfilled=True,not_scientific_result_or_partial_count_change=True))
print('Two existing E984 preparation logs inventoried for ordinary local Git preservation; original science unchanged.')
