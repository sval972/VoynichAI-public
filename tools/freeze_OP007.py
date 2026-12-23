from pathlib import Path
import sys,ast,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
r=read('data/metadata/OP007_preregistration.json')
for p,h in r['bindings'].items():assert sha(p)==h,p
g=read('logs/storage_resume_2026_10_03/OP007_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events']and not g['stop_reason']
q=read('results/OP007/v1/qualification.json');assert q['status']=='PASS'and q['all_owned_children_ended']and len(q['expected_plan_cases'])==78 and len(q['exact_dispatcher_cases'])==7
paths=set(r['bindings'])|{'data/metadata/OP007_preregistration.json','tools/run_registered_stage_OP.py','tools/OP007_plan_A.py','tools/OP007_plan_B.py','tools/qualify_OP007.py','tools/audit_OP007.py','tools/freeze_OP007.py','results/OP007/v1/qualification.json'}|set(q['bindings'])
for tag in ['OP007_registration_v1','OP007_qualification_v1']:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for p in paths:
 if p.endswith('.py'):ast.parse((R/p).read_text('utf8'))
write('data/metadata/OP007_code_freeze.json',dict(utc=now(),bindings={p:sha(p)for p in sorted(paths)},before_independent_replay_and_audit=True,after_original_owned_qualification=True,original_transient_case_arguments_not_individually_journalled=True,existing_base_runtime=dict(path=sys._base_executable,SHA256=hashlib.sha256(Path(sys._base_executable).read_bytes()).hexdigest()),no_source_access=True))
print('OP007 source-free code/fixtures frozen before independent manual replay and retained receipt audit.')
