from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import LR162_io as io
from tools.LR162_verify import check
from tools.LR162_contract import URLS
io.verify();io.assert_launch_permit();reg=io.read(io.REG);freeze=io.read('data/metadata/LR162_code_freeze.json');bindings={**reg['bindings'],**freeze['bindings']};q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free']
for tag in ['LR162_registration_v1','OP_LR162_build_v1','LR162_qualification_v1','OP_LR162_freeze_v1','OP_LR162_launch_gate_v1','LR162_pipeline_v1']:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'];bindings.update({'logs/storage_resume_2026_10_03/'+tag+s:io.sha('logs/storage_resume_2026_10_03/'+tag+s) for s in ['.log','_guard.json']})
start=io.read(io.BASE+'/run/start.json');end=io.read(io.BASE+'/run/summary.json');g=io.read('logs/storage_resume_2026_10_03/LR162_pipeline_v1_guard.json');permit=io.read(io.BASE+'/launch_permit.json');assert freeze['utc']<permit['utc']<start['utc'] and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc'] and g['worker_pid']==start['parent_pid'] and g['script']=='tools/launch_LR162_network.py'
permission=io.read('data/metadata/LR162_network_permission.json');assert permission['sandbox_permissions']=='require_escalated' and permission['approved_exact_URLs']==URLS==[p['URL'] for p in reg['packages']] and permission['execution_scope_record_not_claim_of_human_approval_click'] and permit['utc']<permission['utc']<start['utc'];value=check(io.BASE+'/run',io.RAW)
for folder in [io.BASE+'/run',io.RAW]:
 for p in io.local(folder).rglob('*'):
  if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R).as_posix())
for p in ['data/metadata/LR162_code_freeze.json',io.REG,'data/metadata/LR162_network_permission.json',io.BASE+'/launch_permit.json']:bindings[p]=io.sha(p)
io.write(io.BASE+'/independent_audit.json',dict(utc=io.now(),**value,checked_bindings=len(bindings),bindings=bindings,strict_wire_framing_not_proved=True,shared_JSON_HTTP_hash_primitives_not_independent_grammar_or_security_review=True,no_package_bytes_install_runtime_model_or_native_admission=True));print(json.dumps(dict(P0=value['P0'],P1=value['P1'],P2=value['P2'],requests=value['actual_request_starts'],checked_bindings=len(bindings))))
