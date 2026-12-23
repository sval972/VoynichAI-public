from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import LR157_io as io
from tools.LR157_verify import check
io.verify();reg=io.read('data/metadata/LR157_preregistration.json');freeze=io.read('data/metadata/LR157_code_freeze.json');bindings={**reg['bindings'],**freeze['bindings']};q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and q['negative_final_branches_qualified']
for tag in ['LR157_registration_v1','LR157_qualification_v1','LR157_freeze_v1','LR157_pipeline_v1']:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
 for suffix in ['.log','_guard.json']:
  p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=io.sha(p)
start=io.read(io.BASE+'/run/start.json');end=io.read(io.BASE+'/run/summary.json');g=io.read('logs/storage_resume_2026_10_03/LR157_pipeline_v1_guard.json');assert freeze['utc']<start['utc'] and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc'] and g['worker_pid']==start['parent_pid']
permission=io.read('data/metadata/LR157_network_permission.json');assert permission['sandbox_permissions']=='require_escalated' and permission['trusted_tool_call_not_independent_cryptographic_or_human_proof'] and permission['no_sourcecommands_weights_images_install_model_or_contact_authorized']
value=check(io.BASE+'/run',io.RAW)
for folder in [io.BASE+'/run',io.RAW]:
 for p in io.local(folder).rglob('*'):
  if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
bindings['data/metadata/LR157_network_permission.json']=io.sha('data/metadata/LR157_network_permission.json')
io.write(io.BASE+'/independent_audit.json',dict(utc=io.now(),**value,checked_bindings=len(bindings),bindings=bindings,strict_wire_framing_not_proved=True,external_review=False,no_model_or_native_admission=True));print(json.dumps(dict(P0=value['P0'],P1=value['P1'],P2=value['P2'],requests=value['actual_request_starts'],checked_bindings=len(bindings))))
