from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import LR161_io as io
from tools.LR161_verify import check
io.verify();io.assert_launch_permit();reg=io.read('data/metadata/LR161_preregistration.json');freeze=io.read('data/metadata/LR161_code_freeze.json');bindings={**reg['bindings'],**freeze['bindings']};q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and q['negative_final_branches_qualified']
for tag in ['LR161_registration_v1','OP_LR161_build_v1','LR161_qualification_v1','OP_LR161_freeze_v1','OP_LR161_launch_gate_v1','LR161_pipeline_v1']:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
 for suffix in ['.log','_guard.json']:
  p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=io.sha(p)
start=io.read(io.BASE+'/run/start.json');end=io.read(io.BASE+'/run/summary.json');g=io.read('logs/storage_resume_2026_10_03/LR161_pipeline_v1_guard.json');permit=io.read(io.BASE+'/launch_permit.json');assert freeze['utc']<permit['utc']<start['utc'] and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc'] and g['worker_pid']==start['parent_pid']
permission=io.read('data/metadata/LR161_network_permission.json');assert permission['sandbox_permissions']=='require_escalated' and permission['approved_exact_URL']==reg['URL'] and permission['trusted_tool_call_not_independent_cryptographic_or_human_proof'] and permission['no_model_code_weights_images_or_contact_authorized']
value=check(io.BASE+'/run',io.RAW)
for folder in [io.BASE+'/run',io.RAW]:
 for p in io.local(folder).rglob('*'):
  if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R).as_posix())
for p in ['data/metadata/LR161_code_freeze.json','data/metadata/LR161_preregistration.json','data/metadata/LR161_network_permission.json',io.BASE+'/launch_permit.json']:bindings[p]=io.sha(p)
io.write(io.BASE+'/independent_audit.json',dict(utc=io.now(),**value,checked_bindings=len(bindings),bindings=bindings,strict_wire_framing_not_proved=True,external_review=False,no_package_install_model_or_native_admission=True));print(json.dumps(dict(P0=value['P0'],P1=value['P1'],P2=value['P2'],requests=value['actual_request_starts'],checked_bindings=len(bindings))))
