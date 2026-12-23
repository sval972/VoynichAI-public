from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E1096_technical_preservation import check
assert check();g=read('logs/storage_resume_2026_10_03/OP_E1096_stop_closure_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
cp=read('logs/resume_20261019_checkpoint_308.json');assert cp['closed_scopes']==392 and cp['total_original_P0_partial_scopes']==31
paths=['logs/resume_20261019_checkpoint_308.json','logs/resume_20261023_checkpoint308_E1095_technical_extension.json','data/metadata/E1096_owned_context_stop.json','data/metadata/E1096_process_outcome.json','data/metadata/E1096_exposure_log.json','results/E1096/report_artifact_manifest.json','reports/E1096_OWNED_CONTEXT_PERSISTENCE_STOP_REPORT.md','logs/storage_resume_2026_10_03/OP_E1096_stop_closure_v1_guard.json','tools/extend_checkpoint308_E1096_stop_OP.py']
write('logs/resume_20261023_checkpoint308_E1096_technical_extension.json',dict(utc=now(),status='COMPLETED_OWNED_TECHNICAL_NONPASS_EXTENSION_NOT_A_NEW_SCIENTIFIC_CHECKPOINT',checkpoint=308,closed_scopes=392,original_P0_partials=31,separate_complete_technical_nonpasses=['E901','E933','E1070','E1073','E1095','E1096'],E1096_primary=None,E1096_actual_context_trials=2,E1096_registered_GET_calls=0,goal_active_target_remaining_percent=1,no_actual_flow_repeat=True,bindings={p:sha(p) for p in paths}))
print('CP308 E1096 separate technical extension:392scientific/31partials/six complete nonpasses; no source.')
