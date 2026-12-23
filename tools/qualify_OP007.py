from pathlib import Path
import sys,json,hashlib,copy,shutil
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E844_io import owned,WORKER,decode
from tools.OP007_plan_A import plan as A
from tools.OP007_plan_B import plan as B
reg=read('data/metadata/OP007_preregistration.json');assert reg['before_implementation_or_execution']
for p,h in reg['bindings'].items():assert sha(p)==h,p
base='results/OP007/v1/qualification';(R/base).mkdir(parents=True,exist_ok=False)
phases=['registration','build','qualification','outer_qualification','freeze','launch','authorize','final','read_prepare','read_return','closure']
stems=['register_E9000','build_E9000_OP','qualify_E9000','qualify_E9000_outer','freeze_E9000','issue_E9000_launch_permit','authorize_E9000_call','final_E9000','prepare_E9000_reading','record_E9000_reading','close_E9000']
suffixes=['registration','build','qualification','outer_qualification','freeze','launch_gate','authorize_call','final','reading_prepare','reading_return','closure']
runtimehash=hashlib.sha256(Path(sys._base_executable).read_bytes()).hexdigest();guardbytes=(R/'tools/run_with_storage_base_guard_v4.py').read_bytes()
marker="from pathlib import Path\nPath('tmp/owned-marker.bin').open('xb').write(b'owned-success')\n"
def fixture(label,worker=marker,guard=guardbytes):
 root=R/base/'owned'/label
 for folder in ['tools','data/metadata','logs/storage_resume_2026_10_03','tmp']:(root/folder).mkdir(parents=True,exist_ok=False)
 if guard is not None:(root/'tools/run_with_storage_base_guard_v4.py').open('xb').write(guard)
 rows=[]
 for phase,stem,suffix in zip(phases,stems,suffixes):
  for version in [1,2,99]:
   p='tools/'+stem+(''if version==1 else'_v'+str(version))+'.py';body=worker.encode('utf8');(root/p).open('xb').write(body)
   if version==1:rows.append(dict(phase=phase,script=p,script_sha256=hashlib.sha256(body).hexdigest(),guard_tag='OP_E9000_'+suffix+'_v1',version=1))
 m=dict(version='OP007_STAGE_V1',scope='E9000',guard_sha256=hashlib.sha256(guard if guard is not None else guardbytes).hexdigest(),runtime_sha256=runtimehash,stages=rows)
 return root,m
root,m=fixture('pure');tests=[]
def trial(name,value,phase='authorize',accept=False,workspace=root):
 answers=[];original=copy.deepcopy(value)
 for fn in [A,B]:
  try:answer=fn(value,phase,workspace)
  except(ValueError,TypeError,KeyError,FileNotFoundError,UnicodeError,IndexError):answer=None
  assert(answer is not None)==accept,name;answers.append(answer)
 assert answers[0]==answers[1]and value==original,name
 tests.append(dict(name=name,expected='ACCEPT'if accept else'REFUSE'));return answers[0]
for version in [1,2,99]:
 e=copy.deepcopy(m)
 for row,stem,suffix in zip(e['stages'],stems,suffixes):row.update(version=version,script='tools/'+stem+(''if version==1 else'_v'+str(version))+'.py',guard_tag='OP_E9000_'+suffix+'_v'+str(version))
 for phase in phases:
  p=trial('valid_'+phase+'_v'+str(version),e,phase,True);i=phases.index(phase)
  assert p['script']==e['stages'][i]['script']and p['guard_tag']=='OP_E9000_'+suffixes[i]+'_v'+str(version)
mutations=[('extra_manifest_key',lambda e:e.update(extra=True)),('missing_manifest_key',lambda e:e.pop('scope')),('wrong_schema_version',lambda e:e.update(version='OP007_STAGE_V2')),('bool_scope',lambda e:e.update(scope=True)),('scope_short',lambda e:e.update(scope='E99')),('scope_long',lambda e:e.update(scope='E123456')),('scope_Unicode',lambda e:e.update(scope='E９０００')),('scope_slash',lambda e:e.update(scope='E9000/')),('empty_stages',lambda e:e.update(stages=[])),('not_list',lambda e:e.update(stages={})),('too_many',lambda e:e.update(stages=e['stages']*2)),('duplicate_stage',lambda e:e['stages'].append(copy.deepcopy(e['stages'][0]))),('extra_stage_key',lambda e:e['stages'][0].update(extra=True)),('missing_stage_key',lambda e:e['stages'][0].pop('script')),('wrong_phase',lambda e:e['stages'][0].update(phase='arbitrary')),('list_phase',lambda e:e['stages'][0].update(phase=[])),('guard_self_in_authorization_slot',lambda e:e['stages'][6].update(script='tools/run_with_storage_base_guard_v4.py')),('dispatcher_self',lambda e:e['stages'][6].update(script='tools/run_registered_stage_OP.py')),('wrong_scope_script',lambda e:e['stages'][6].update(script='tools/authorize_E9001_call.py')),('wrong_stage_script',lambda e:e['stages'][6].update(script='tools/final_E9000.py')),('traversal',lambda e:e['stages'][6].update(script='tools/../tools/authorize_E9000_call.py')),('absolute',lambda e:e['stages'][6].update(script=str(root/'tools/authorize_E9000_call.py'))),('backslash',lambda e:e['stages'][6].update(script='tools\\authorize_E9000_call.py')),('shell_text',lambda e:e['stages'][6].update(script='tools/authorize_E9000_call.py;echo x')),('wrong_guard_slot',lambda e:e['stages'][6].update(guard_tag='OP_E9000_final_v1')),('wrong_guard_scope',lambda e:e['stages'][6].update(guard_tag='OP_E9001_authorize_call_v1')),('wrong_guard_version',lambda e:e['stages'][6].update(guard_tag='OP_E9000_authorize_call_v2')),('boolean_version',lambda e:e['stages'][6].update(version=True)),('float_version',lambda e:e['stages'][6].update(version=1.0)),('zero_version',lambda e:e['stages'][6].update(version=0)),('version100',lambda e:e['stages'][6].update(version=100)),('bad_target_digest',lambda e:e['stages'][6].update(script_sha256='0'*64)),('digest_nonstring',lambda e:e['stages'][6].update(script_sha256=0)),('digest_uppercase',lambda e:e['stages'][6].update(script_sha256='A'*64)),('guard_digest_mismatch',lambda e:e.update(guard_sha256='0'*64)),('runtime_digest_mismatch',lambda e:e.update(runtime_sha256='0'*64)),('malformed_guard_digest',lambda e:e.update(guard_sha256='a'*63)),('no_requested_phase',lambda e:e.update(stages=[x for x in e['stages']if x['phase']!='authorize'])),('missing_target',lambda e:e['stages'][6].update(version=98,script='tools/authorize_E9000_call_v98.py',guard_tag='OP_E9000_authorize_call_v98'))]
for name,mut in mutations:
 e=copy.deepcopy(m);mut(e);trial(name,e)
trial('unknown_requested_phase',m,phase='unknown');trial('nonstring_requested_phase',m,phase=False)
for label,kind in [('occupied_guard','guard'),('occupied_log','log'),('occupied_dispatch','dispatch')]:
 r,e=fixture(label);tag=e['stages'][6]['guard_tag']
 if kind=='dispatch':(r/'logs/stage_dispatch'/tag).mkdir(parents=True)
 else:(r/'logs/storage_resume_2026_10_03'/(tag+('_guard.json'if kind=='guard'else'.log'))).open('xb').write(b'owned-original')
 trial(label,e,workspace=r)
r,e=fixture('missing_guard',guard=None);trial('missing_guard',e,workspace=r)
strict=[]
for name,data in [('duplicate',b'{"x":1,"x":2}'),('nonfinite',b'{"x":NaN}'),('surrogate',b'{"x":"\\ud800"}'),('badUTF8',b'\xff')]:
 try:decode(data)
 except(ValueError,UnicodeError):strict.append(name)
 else:raise AssertionError(name)
def snapshot(r):return{p.relative_to(r).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()for p in r.rglob('*')if p.is_file()}
def invoke(label,r,e,expected,kind='authorize'):
 mp='data/metadata/E9000_stage_manifest.json'
 if not(r/mp).exists():write((r/mp).relative_to(R).as_posix(),e)
 before=snapshot(r);stem=base+'/'+label+'_dispatcher';cmd=[WORKER,'-I','-S','-B','-X','utf8','tools/run_registered_stage_OP.py','--owned-root',str(r),mp,kind]
 t=owned(cmd,stem,60);write(stem+'_terminal.json',t);assert t['child_ended']and not t['timeout']and(t['returncode']==0)==(expected=='PASS_CHECKED_STAGE')
 folder=r/'logs/stage_dispatch'/('OP_E9000_authorize_call_v1');result=read((folder/'return.json').relative_to(R).as_posix())if(folder/'return.json').exists()else None
 if expected=='PREFLIGHT_REFUSAL':assert snapshot(r)==before # A replay preserves an existing receipt; a fresh refusal creates none.
 else:assert result['status']==expected
 return dict(name=label,expected=expected,root=r.relative_to(R).as_posix(),manifest=(r/mp).relative_to(R).as_posix(),terminal=stem+'_terminal.json',before=before,after=snapshot(r),dispatch_return=(folder/'return.json').relative_to(R).as_posix()if result is not None else None)
actual=[]
r,e=fixture('real_success');actual.append(invoke('real_success',r,e,'PASS_CHECKED_STAGE'));assert(r/'tmp/owned-marker.bin').read_bytes()==b'owned-success'
actual.append(invoke('replay_refusal',r,e,'PREFLIGHT_REFUSAL'))
r,e=fixture('real_worker_failure',worker='raise SystemExit(7)\n');actual.append(invoke('real_worker_failure',r,e,'FAILED_CHECKED_STAGE'));assert not(r/'tmp/owned-marker.bin').exists()
r,e=fixture('wrong_script');e['stages'][6]['script']='tools/run_with_storage_base_guard_v4.py';actual.append(invoke('wrong_script',r,e,'PREFLIGHT_REFUSAL'));assert not(r/'tmp/owned-marker.bin').exists()
r,e=fixture('missing_receipt_stub',guard=b'raise SystemExit(0)\n');actual.append(invoke('missing_receipt_stub',r,e,'PARTIAL_GUARD_RECEIPT_MISSING'))
r,e=fixture('malformed_receipt_stub',guard=b"from pathlib import Path\nimport sys\nPath('logs/storage_resume_2026_10_03/'+sys.argv[2]+'_guard.json').write_bytes(b'{\\\"x\\\":1,\\\"x\\\":2}')\n");actual.append(invoke('malformed_receipt_stub',r,e,'PARTIAL_GUARD_RECEIPT_INVALID'))
mutating="from pathlib import Path\np=Path(__file__);p.open('ab').write(b'# owned mutation\\n')\n"
r,e=fixture('changed_target',worker=mutating);actual.append(invoke('changed_target',r,e,'PARTIAL_BOUND_BYTES_CHANGED'))
bindings={p.relative_to(R).as_posix():sha(p.relative_to(R))for p in(R/base).rglob('*')if p.is_file()}
write('results/OP007/v1/qualification.json',dict(utc=now(),status='PASS',expected_plan_cases=tests,strict_JSON_refusals=strict,exact_dispatcher_cases=actual,sourcefree_owned_only=True,real_guard_used_for_success_worker_failure_changed_target=True,missing_and_invalid_guard_receipts_use_explicit_owned_stubs=True,symlink_creation_not_executed_resolved_containment_code_only=True,all_owned_children_ended=True,bindings=bindings,no_source_or_native_or_holdout_request=True))
print(json.dumps(dict(status='PASS',plan_cases=len(tests),strict_refusals=len(strict),exact_dispatcher_cases=len(actual),all_owned_children_ended=True)))
