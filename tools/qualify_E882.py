from pathlib import Path
import sys,json,copy,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E882_io as io,E882_producer as p,E882_reference as q
from tools.E882_fixtures import good,fake_provider,FakeVersion
from tools.run_E882 import pipeline
from tools.E882_verify import check
from tools.E882_reader import text
OUT=io.BASE+'/qualification';io.local(OUT).mkdir(parents=True);cases=[]
def spec():return dict(sequence_length=5,sequence_cap=16,string_scalar_cap=256,integer_min=0,integer_max=4294967295,named_fields=['major','minor','build','platform','service_pack','platform_version','product_type','service_pack_major'],required_named_fields=['major','minor','build','platform_version'])
def pair(data,ready):
 a=p.capture(fake_provider(copy.deepcopy(data)),spec());b=q.capture(fake_provider(copy.deepcopy(data)),spec());assert a['ready']==b['ready']==ready and a['query_calls']==b['query_calls']==(0 if data.get('unavailable') else 1) and a['observation']==b['observation'],(a,b);return a
v=pair(good(),True);assert v['observation']['sequence']['items'][2]['value']==12345 and v['observation']['named']['platform_version']['value']==[10,0,23456];cases.append('hand_distinct_compatibility_vs_platform_triplets_preserved')
d=good();d['named']['platform_version']['items']=[10,0,12345];assert pair(d,True)['observation']['named']['platform_version']['value']==[10,0,12345];cases.append('same_triplet_families_also_valid')
for field in ['platform','service_pack','product_type','service_pack_major']:
 d=good();del d['named'][field];assert pair(d,True)['observation']['named'][field]['status']=='UNKNOWN_ABSENT';cases.append('optional_'+field+'_absent_stays_UNKNOWN')
for field in ['major','minor','build','platform_version']:
 d=good();del d['named'][field];pair(d,False);cases.append('required_'+field+'_missing_refuses')
for label,alter in [('bool_major',lambda d:d['named'].__setitem__('major',True)),('negative_build',lambda d:d['named'].__setitem__('build',-1)),('huge_int',lambda d:d['named'].__setitem__('minor',4294967296)),('bad_sequence_length',lambda d:d['sequence'].pop()),('sequence_bool',lambda d:d['sequence'].__setitem__(0,True)),('sequence_string_wrong',lambda d:d['sequence'].__setitem__(4,None)),('named_mismatch',lambda d:d['named'].__setitem__('major',11)),('optional_mismatch',lambda d:d['named'].__setitem__('platform',3)),('unsupported_optional',lambda d:d['named'].__setitem__('product_type',{'kind':'unsupported'})),('oversize_string',lambda d:d['named'].__setitem__('service_pack','X'*257)),('nonscalar_string',lambda d:d['named'].__setitem__('service_pack','X\ud800')),('PV_list_not_tuple',lambda d:d['named'].__setitem__('platform_version',[10,0,23456])),('PV_wrong_length',lambda d:d['named']['platform_version'].__setitem__('items',[10,0])),('PV_bool',lambda d:d['named']['platform_version'].__setitem__('items',[10,True,23456])),('PV_zero_major',lambda d:d['named']['platform_version'].__setitem__('items',[0,0,23456])),('PV_zero_build',lambda d:d['named']['platform_version'].__setitem__('items',[10,0,0]))]:
 d=good();alter(d);pair(d,False);cases.append(label)
pair({'unavailable':True},False);cases.append('API_unavailable_zero_calls_no_fallback');r=pair({'raise':True},False);assert r['diagnostic']=={'type':'OSError','message':'SYNTHETIC_API_REFUSAL'};cases.append('API_exception_preserved_exact_one_call')
class NoReprVersion(FakeVersion):
 def __repr__(self):raise AssertionError('repr invoked')
 def __str__(self):raise AssertionError('str invoked')
 def __getattribute__(self,name):
  if name not in ['major','minor','build','platform','service_pack','platform_version','product_type','service_pack_major']:raise AssertionError('unregistered attribute:'+name)
  return tuple.__getattribute__(self,name)
for module in [p,q]:
 calls=[0]
 def query():calls[0]+=1;return NoReprVersion(good())
 v=module.capture(query,spec());assert v['ready'] and calls==[1];cases.append(module.__name__+'_onecall_no_repr_unknownattrs_or_builtin_file')
class Endless(FakeVersion):
 def __iter__(self):
  while True:yield 0
v=q.capture(lambda:Endless(good()),spec());assert not v['ready'] and v['query_calls']==1;cases.append('reference_iteration_bounded_even_if_len_lies')
def make(folder,wrong=False):
 io.local(folder).mkdir();source=folder+'/input.json';io.write(source,dict(spec=spec(),fake=good(),wrong_producer=wrong));return source
for wrong in [False,True]:
 folder=OUT+('/paired_wrong' if wrong else '/paired_good');source=make(folder,wrong);assert pipeline(folder+'/run',source);a=check(folder+'/run',source);assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['prediction_bounded_data_and_interpreter_agreement']==(not wrong);cases.append('actual_owned_fake_API_pair_'+str(wrong))
 if not wrong:positive=a
s=text(positive);assert s.isascii() and len(s)<8000;cases.append('derived_API_summary_bound');v=copy.deepcopy(positive);v['projection']['SYNTHETIC']='X'*8001
try:text(v)
except ValueError:cases.append('summary_cap_refuses')
else:raise AssertionError('summarycap')
stages=[]
for variant in ['failed_worker','missing_result','timeout','deadline','corrupt_receipt']:
 folder=OUT+'/stage_'+variant;source=make(folder)
 def owner(cmd,stem,timeout):
  producer='producer'in cmd
  if producer and variant=='failed_worker':io.write(stem+'.json',dict(SYNTHETIC_COLLISION=True))
  result=io.owned(cmd,stem,.000001 if producer and variant=='timeout' else timeout)
  if producer and variant=='missing_result' and result['returncode']==0:io.local(stem+'.json').rename(io.local(folder+'/preserved_original_result.json'))
  return result
 ticks=iter([0,91,92]) if variant=='deadline' else None;complete=pipeline(folder+'/run',source,owner,clock=(lambda:next(ticks)) if ticks else time.monotonic)
 if variant=='corrupt_receipt':
  path=folder+'/run/reference.json';v=io.read(path);io.local(path).rename(io.local(folder+'/preserved_original_reference.json'));v['source_SHA256']='0'*64;io.write(path,v)
  try:check(folder+'/run',source)
  except AssertionError:stages.append(dict(variant=variant,rejected=True))
  else:raise AssertionError(variant)
 else:assert not complete and check(folder+'/run',source)['P0']=='PARTIAL_REQUIRED_STAGE_OR_DEADLINE';stages.append(dict(variant=variant,P0='PARTIAL_REQUIRED_STAGE_OR_DEADLINE'))
assert not io.local(io.BASE+'/run').exists() and not (R/'cache/E882').exists() and not any(m in sys.modules for m in ['torch','torchvision','open_clip','timm','numpy','PIL','ftfy','safetensors','pydantic','pydantic_core'])
reused=['results/E865/v1/qualification.json','results/E865/v1/qualification_batch.json'];assert all(io.read(p)['status']=='PASS' for p in reused)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,staged_failures=stages,actual_getwindowsversion_query_calls=0,fake_providers_only=True,reused_E865_reader5_process3_gate10_NOTfresh=True,reused_bindings={p:io.sha(p) for p in reused},no_WMI_shell_sourcehelper_adapter_targetpackage_model_manuscript=True,all_owned_children_ended=True));print(json.dumps(dict(status='PASS',cases=len(cases),staged_failures=len(stages),actual_API_queries=0)))
