from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E1095_technical_preservation import check
assert check();g=read('logs/storage_resume_2026_10_03/OP_E1095_stop_closure_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
p=read('data/metadata/E1095_pre_source_gate_stop.json');c=read('logs/resume_20261019_checkpoint_308.json');assert c['closed_scopes']==392 and c['total_original_P0_partial_scopes']==31
paths=['logs/resume_20261019_checkpoint_308.json','data/metadata/E1095_pre_source_gate_stop.json','data/metadata/E1095_process_outcome.json','data/metadata/E1095_exposure_log.json','results/E1095/report_artifact_manifest.json','reports/E1095_PRE_SOURCE_OWNED_CONTEXT_PERMISSION_STOP_REPORT.md','logs/storage_resume_2026_10_03/OP_E1095_stop_closure_v1_guard.json','tools/extend_checkpoint308_E1095_stop_OP.py']
write('logs/resume_20261023_checkpoint308_E1095_technical_extension.json',dict(utc=now(),status='COMPLETED_PRE_SOURCE_TECHNICAL_NONPASS_EXTENSION_NOT_A_NEW_SCIENTIFIC_CHECKPOINT',checkpoint=308,closed_scopes=392,original_P0_partials=31,separate_complete_technical_nonpasses=['E901','E933','E1070','E1073','E1095'],E1095_primary=None,E1095_owned_reviewed_preflight_invocations=1,E1095_registered_GET_calls=0,E1095_normal_missing_paths=p['original_missing_paths'],goal_active_target_remaining_percent=1,no_runtime_or_source_retry=True,bindings={x:sha(x) for x in paths}))
print('CP308 operational extension:392scientific closed/31partials/five separate technicalnonpasses; no source/runtime retry.')
