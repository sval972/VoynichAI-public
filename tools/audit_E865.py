from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E865_io as io,E865_contract as p
from tools.E865_verify import check
io.verify();io.assert_launch_permit();a=check(io.BASE+'/run',io.RAW);reg=io.read(io.REG);freeze=io.read('data/metadata/E865_code_freeze.json');permit=io.read(io.BASE+'/launch_permit.json');permission=io.read('data/metadata/E865_network_permission.json');assert permission['approved_exact_URLs']==[x['URL'] for x in p.ASSETS] and permission['sandbox_permissions']=='require_escalated' and permission['trusted_tool_call_not_independent_cryptographic_or_human_proof'] and permission['no_install_model_or_contact_authorized']
g=io.read('logs/storage_resume_2026_10_03/E865_pipeline_v1_guard.json');start=io.read(io.BASE+'/run/start.json');end=io.read(io.BASE+'/run/summary.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'] and g['worker_pid']==start['parent_pid'] and freeze['utc']<permit['utc']<permission['utc']<start['utc'] and g['started_utc']<=permission['utc']<start['utc']<=end['utc']<=g['finished_utc']
paths=list(reg['bindings'])+list(freeze['bindings'])+[io.REG,'data/metadata/E865_code_freeze.json','data/metadata/E865_network_permission.json',io.BASE+'/launch_permit.json']+[p.relative_to(R).as_posix() for folder in [io.BASE+'/run',io.RAW] for p in io.local(folder).rglob('*') if p.is_file()]
for tag in ['OP_E865_freeze_v1','OP_E865_launch_gate_v1','E865_pipeline_v1']:
 gg=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert gg['worker_returncode']==0 and not gg['storage_events'] and not gg['stop_reason'];paths+=['logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']]
a.update(utc=io.now(),bindings={p:io.sha(p) for p in sorted(set(paths))},strict_wire_framing_not_claimed=True,original_independent_final_once=True,no_ZIP_parse_code_install_model_native=True);a['checked_bindings']=len(a['bindings']);io.write(io.BASE+'/independent_audit.json',a);print(json.dumps({k:a[k] for k in ['P0','P1','checked_bindings']}))
