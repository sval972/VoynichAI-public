"""Independent manual-plan replay and retained dispatch/guard audit; no producer imports."""
from pathlib import Path
import sys,hashlib,copy,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E844_io import decode
from tools.OP007_plan_B import plan
freeze=read('data/metadata/OP007_code_freeze.json')
for p,h in freeze['bindings'].items():assert sha(p)==h,p
q=read('results/OP007/v1/qualification.json');assert q['status']=='PASS'and q['all_owned_children_ended']and len(q['expected_plan_cases'])==78 and len(q['strict_JSON_refusals'])==4 and len(q['exact_dispatcher_cases'])==7
for p,h in q['bindings'].items():assert sha(p)==h,p
gp='logs/storage_resume_2026_10_03/OP007_qualification_v1_guard.json';g=read(gp);assert g['worker_returncode']==0 and not g['storage_events']and not g['stop_reason']
for oldscope in ['E952','E954']:
 a=read('data/metadata/'+oldscope+'_process_partial.json');assert all(not(R/p).exists()for p in a['original_missing_paths'])
root=R/'results/OP007/v1/qualification/owned/pure';runtime=Path(sys._base_executable).resolve()
pairs=[('registration','register_E9000','registration'),('build','build_E9000_OP','build'),('qualification','qualify_E9000','qualification'),('outer_qualification','qualify_E9000_outer','outer_qualification'),('freeze','freeze_E9000','freeze'),('launch','issue_E9000_launch_permit','launch_gate'),('authorize','authorize_E9000_call','authorize_call'),('final','final_E9000','final'),('read_prepare','prepare_E9000_reading','reading_prepare'),('read_return','record_E9000_reading','reading_return'),('closure','close_E9000','closure')]
frames=[]
for version in [1,2,99]:
 rows=[]
 for phase,stem,suffix in pairs:
  script='tools/'+stem+(''if version==1 else'_v'+str(version))+'.py'
  rows.append(dict(phase=phase,script=script,script_sha256=sha((root/script).relative_to(R)),guard_tag='OP_E9000_'+suffix+'_v'+str(version),version=version))
 m=dict(version='OP007_STAGE_V1',scope='E9000',guard_sha256=sha((root/'tools/run_with_storage_base_guard_v4.py').relative_to(R)),runtime_sha256=hashlib.sha256(runtime.read_bytes()).hexdigest(),stages=rows)
 for phase,stem,suffix in pairs:
  answer=plan(m,phase,root);expected_script='tools/'+stem+(''if version==1 else'_v'+str(version))+'.py';expected_tag='OP_E9000_'+suffix+'_v'+str(version)
  assert answer['command']==[str(runtime),'-B','-X','utf8',str(root/'tools/run_with_storage_base_guard_v4.py'),expected_script,expected_tag]
  frames.append(dict(name=phase+'_v'+str(version),manifest=m,phase=phase,expected='ACCEPT',plan=answer))
m=copy.deepcopy(frames[0]['manifest']);bad=[]
for script in ['tools/run_with_storage_base_guard_v4.py','tools/run_registered_stage_OP.py','tools/final_E9000.py','tools/authorize_E9001_call.py','tools/../tools/authorize_E9000_call.py','tools\\authorize_E9000_call.py','tools/authorize_E9000_call.py;echo x']:
 e=copy.deepcopy(m);e['stages'][6]['script']=script;bad.append(('target_'+script,e))
for key,value in [('guard_tag','OP_E9000_final_v1'),('guard_tag','OP_E9001_authorize_call_v1'),('guard_tag','OP_E9000_authorize_call_v2'),('script_sha256','0'*64),('script_sha256',False),('version',True),('version',0),('version',100)]:
 e=copy.deepcopy(m);e['stages'][6][key]=value;bad.append((key+'_'+str(value),e))
for key,value in [('guard_sha256','0'*64),('runtime_sha256','0'*64),('scope','E９０００'),('version','WRONG'),('stages',[]),('stages',{})]:
 e=copy.deepcopy(m);e[key]=value;bad.append((key+'_'+str(value),e))
e=copy.deepcopy(m);e['stages'].append(copy.deepcopy(e['stages'][6]));bad.append(('duplicate',e))
e=copy.deepcopy(m);e['extra']=1;bad.append(('extra',e))
for name,e in bad:
 try:plan(e,'authorize',root)
 except(ValueError,TypeError,KeyError,FileNotFoundError):pass
 else:raise AssertionError(name)
 frames.append(dict(name=name,manifest=e,phase='authorize',expected='REFUSE'))
write('results/OP007/v1/independent_plan_case_journal.json',dict(utc=now(),sourcefree=True,cases=frames,original_qualification_case_arguments_not_individually_journalled=True,this_is_new_independent_replay_not_reconstruction_of_original_transient_arguments=True))
outcomes=[]
for row in q['exact_dispatcher_cases']:
 r=R/row['root'];assert r.resolve().is_relative_to(R/'results/OP007/v1/qualification/owned')
 current={p.relative_to(r).as_posix():sha(p.relative_to(R))for p in r.rglob('*')if p.is_file()};assert current==row['after'],row['name']
 t=read(row['terminal']);assert t['child_ended']and not t['timeout']and t['command'][6]=='tools/run_registered_stage_OP.py'and t['command'][7:]==['--owned-root',str(r),'data/metadata/E9000_stage_manifest.json','authorize']
 assert(t['returncode']==0)==(row['expected']=='PASS_CHECKED_STAGE')
 m=read(row['manifest']);tag='OP_E9000_authorize_call_v1';folder=r/'logs/stage_dispatch'/tag;receipt=read(row['dispatch_return'])if row['dispatch_return']else None
 if row['expected']=='PREFLIGHT_REFUSAL':assert row['before']==row['after']
 else:
  assert receipt['status']==row['expected'];intent=read((folder/'intent.json').relative_to(R));assert receipt['intent_SHA256']==sha((folder/'intent.json').relative_to(R))and receipt['manifest_SHA256']==intent['manifest_SHA256']==sha(row['manifest'])
  assert intent['plan']['command']==[str(runtime),'-B','-X','utf8',str(r/'tools/run_with_storage_base_guard_v4.py'),'tools/authorize_E9000_call.py',tag]
  for raw in receipt['raw_outputs'].values():assert sha((r/raw['path']).relative_to(R))==raw['SHA256']and(r/raw['path']).stat().st_size==raw['bytes']
  guard=r/'logs/storage_resume_2026_10_03'/(tag+'_guard.json')
  if row['expected']=='PARTIAL_GUARD_RECEIPT_MISSING':assert not guard.exists()and receipt['guard_receipt_path']is None
  elif row['expected']=='PARTIAL_GUARD_RECEIPT_INVALID':
   try:decode(guard.read_bytes())
   except(ValueError,UnicodeError):pass
   else:raise AssertionError('invalid stub not invalid')
  else:
   z=read(guard.relative_to(R));assert z['script']=='tools/authorize_E9000_call.py'and not z['stop_reason']and z['storage_events']==[]
   assert z['worker_returncode']==(7 if row['expected']=='FAILED_CHECKED_STAGE'else 0)
  if row['expected']=='PARTIAL_BOUND_BYTES_CHANGED':assert receipt['bound_bytes_unchanged']is False and sha((r/'tools/authorize_E9000_call.py').relative_to(R))!=m['stages'][6]['script_sha256']
  else:assert receipt['bound_bytes_unchanged']is True
 if row['name']=='real_success':assert(r/'tmp/owned-marker.bin').read_bytes()==b'owned-success'
 if row['name']in ['real_worker_failure','wrong_script']:assert not(r/'tmp/owned-marker.bin').exists()
 outcomes.append(dict(name=row['name'],expected=row['expected'],verified=True,terminal_SHA256=sha(row['terminal'])))
for p,h in freeze['bindings'].items():assert sha(p)==h,p
bindings={**freeze['bindings'],'data/metadata/OP007_code_freeze.json':sha('data/metadata/OP007_code_freeze.json'),'results/OP007/v1/independent_plan_case_journal.json':sha('results/OP007/v1/independent_plan_case_journal.json')}
write('results/OP007/v1/independent_audit.json',dict(utc=now(),P0='PASS_OPERATIONAL_SOURCEFREE',prediction_pass=True,bindings=bindings,independent_manual_plan_replay_accepts=33,independent_manual_plan_replay_refusals=len(bad),original_joint_qualification_cases=78,strict_JSON_cases=4,exact_dispatcher_cases=outcomes,all_owned_children_ended=True,no_source_or_native_or_protected_access=True,no_research_scope_count_increment=True,limits=['Same agent and shared runtime/filesystem/hash/strictJSON assumptions','No independent OS parent-PID trace for dispatcher guard child','Missing/malformed receipt cases use explicitly owned stub guards','Symlink creation not executed; resolved containment reviewed only','Original qualification transient case arguments not individually retained; frozen script and new independent replay journal are distinct','Checked dispatcher only protects launches made through it; does not prevent arbitrary separate shell commands','No added general worker deadline; existing guard and registered stage deadlines apply']))
print(json.dumps(dict(P0='PASS_OPERATIONAL_SOURCEFREE',independent_accepts=33,independent_refusals=len(bad),dispatcher_cases=len(outcomes),all_owned_children_ended=True)))
