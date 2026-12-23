from pathlib import Path
import sys,copy,os,json,hashlib,types
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E883_io as io
from tools.E883_adapter import VersionSlot,AdapterRefusal
from tools.E883_adapter_reference import verify,digest
from tools.E883_synthetic import make_spec,owned_module,call_adapter,_syscmd_ver,exercise
from tools.E882_fixtures import fake_provider,good
original_real_slot=vars(sys.modules['platform']).get('_syscmd_ver') if 'platform'in sys.modules else None
cases=[];start=io.now();spec=make_spec();state=exercise(spec);end=io.now()
assert verify(state,spec,os.getpid(),start,end,['SYNTHETIC_ORCHESTRATION_ONLY'],True)['valid'];cases.append('normal_return_and_independent_receipt')
def refuse(label,mutate=None,invoke=None,body_error=False,foreign=False,expected_calls=None):
 s=copy.deepcopy(spec);m=owned_module();count=[0]
 def query():count[0]+=1;return fake_provider(good())()
 if mutate:mutate(s,m)
 a=VersionSlot(m,s,lambda:'SYNTHETIC_ORCHESTRATION_ONLY',query=query,synthetic=True)
 try:
  with a:
   if body_error:raise LookupError('SYNTHETIC_TARGET_ERROR')
   if foreign:m._syscmd_ver=object()
   elif invoke:invoke(a)
   else:call_adapter(a)
 except (AdapterRefusal,LookupError):pass
 else:raise AssertionError(label)
 assert m._syscmd_ver is _syscmd_ver and a.state['restore_done'] and a.state['restored_is_original'],label
 if expected_calls is not None:assert count[0]==expected_calls,(label,count)
 cases.append(label)
refuse('positional_before_API',invoke=lambda a:call_adapter(a,object()),expected_calls=0)
refuse('keyword_before_API',invoke=lambda a:call_adapter(a,SECRET_SENTINEL=object()),expected_calls=0)
refuse('wrong_caller_before_API',invoke=lambda a:a(),expected_calls=0)
refuse('wrong_OS_before_API',lambda s,m:s.__setitem__('expected_sys_platform','SYNTHETIC_WRONG_OS'),expected_calls=0)
refuse('wrong_source_hash_before_install',lambda s,m:s.__setitem__('platform_source_SHA256','0'*64),expected_calls=0)
refuse('wrong_source_size',lambda s,m:s.__setitem__('platform_source_bytes',0),expected_calls=0)
refuse('wrong_original_line',lambda s,m:s.__setitem__('original_function_firstline',0),expected_calls=0)
refuse('changed_API_hash',lambda s,m:s.__setitem__('expected_API_observation_SHA256','0'*64),expected_calls=1)
refuse('changed_platform_version',lambda s,m:s.__setitem__('expected_platform_version',[10,0,999]),expected_calls=1)
refuse('changed_return',lambda s,m:s.__setitem__('expected_adapter_return',['','','10.0.12345']),expected_calls=1)
refuse('target_exception_restores',body_error=True,expected_calls=0)
refuse('foreign_slot_restores_and_fails',foreign=True,expected_calls=0)
def cap(a):
 for _ in range(5):call_adapter(a)
refuse('fifth_call_refused_four_queries',invoke=cap,expected_calls=4)
def changed(s,m):s['caller_callline']+=1
refuse('wrong_caller_line_before_API',changed,expected_calls=0)
for label,data in [('unsupported_API',dict(sequence=[True,0,12345,2,''],named=good()['named'])),('API_failure',{**good(),'raise':True}),('API_missing_required',dict(sequence=good()['sequence'],named={k:v for k,v in good()['named'].items() if k!='platform_version'}))]:
 m=owned_module();a=VersionSlot(m,spec,lambda:'SYNTHETIC_ORCHESTRATION_ONLY',query=fake_provider(data),synthetic=True)
 try:
  with a:call_adapter(a)
 except AdapterRefusal:pass
 else:raise AssertionError(label)
 assert m._syscmd_ver is _syscmd_ver;cases.append(label)
mutations=[('no_calls',lambda v:v.__setitem__('events',[])),('not_restored',lambda v:v.__setitem__('restored_is_original',False)),('foreign_slot',lambda v:v.__setitem__('slot_before_exit_is_adapter',False)),('source_changed',lambda v:v['source_after'].__setitem__('SHA256','0'*64)),('wrong_PID',lambda v:v['events'][0].__setitem__('pid',1)),('wrong_stage',lambda v:v['events'][0].__setitem__('declared_stage','UNREGISTERED')),('args',lambda v:v['events'][0].__setitem__('argument_count',1)),('caller',lambda v:v['events'][0]['caller'].__setitem__('line',0)),('call_time',lambda v:v['events'][0].__setitem__('utc','9999-01-01T00:00:00+00:00')),('APIhash',lambda v:v['events'][0].__setitem__('API_observation_SHA256','0'*64)),('return',lambda v:v['events'][0].__setitem__('returned',['','','10.0.12345'])),('refusal',lambda v:v.__setitem__('refused_calls',1)),('overflow',lambda v:v.__setitem__('overflow_calls',1)),('APIcalls',lambda v:v['events'][0]['API'].__setitem__('query_calls',2)),('lifecycle',lambda v:v['lifecycle_errors'].append('SYNTHETIC'))]
for label,mutate in mutations:
 v=copy.deepcopy(state);mutate(v);assert not verify(v,spec,os.getpid(),start,end,['SYNTHETIC_ORCHESTRATION_ONLY'],True)['valid'],label;cases.append('independent_'+label+'_refused')
ledger=[dict(stage='SYNTHETIC_ORCHESTRATION_ONLY',utc=start)]
assert verify(state,spec,os.getpid(),start,end,ledger,True)['valid'];cases.append('timestamped_stage_link_positive')
wrong=[dict(stage='SYNTHETIC_OTHER',utc=start)]
assert not verify(state,spec,os.getpid(),start,end,wrong,True)['valid'];cases.append('timestamped_wrong_stage_refused')
late=[dict(stage='SYNTHETIC_ORCHESTRATION_ONLY',utc=end)]
assert not verify(state,spec,os.getpid(),start,end,late,True)['valid'];cases.append('stage_after_event_refused')
assert 'SECRET_SENTINEL'not in json.dumps(state) and not any(n in sys.modules for n in ['torch','open_clip','numpy','PIL','safetensors'])
if original_real_slot is not None:assert vars(sys.modules['platform'])['_syscmd_ver']is original_real_slot
io.write(io.BASE+'/qualification_adapter_v3.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,real_API_queries=0,real_platform_slot_changes=0,owned_synthetic_modules_only=True,no_target_imports=True));print(json.dumps(dict(status='PASS',cases=len(cases))))
