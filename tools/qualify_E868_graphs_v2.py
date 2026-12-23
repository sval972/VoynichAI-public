from pathlib import Path
import sys,json,copy,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E868_io as io
from tools.run_E868 import pipeline
from tools.E868_verify import check
from tools.E868_reader import text
OUT=io.BASE+'/qualification/graphs_v2';io.local(OUT).mkdir();env=io.read('results/operations/bioclip_target_environment_20261019/environment.json')['environment'];cases=[]

def node(name,version='1.0',deps=None,python=None,tier=0):
 return dict(name=name,version=version,tier=tier,kind='SYNTHETIC',source='SYNTHETIC_NOT_REAL_METADATA',source_SHA256='a'*64,headers={'Name':[name],'Version':[version],'Requires-Python':[] if python is None else python,'Requires-Dist':[] if deps is None else deps},presence={'Name':True,'Version':True,'Requires-Python':python is not None,'Requires-Dist':deps is not None})
def inputs(rows,seeds=None):return dict(environment=copy.deepcopy(env),registry=rows,seeds=['a'] if seeds is None else seeds)
def evaluate(label,data,complete=True,codes=None,refusal=False):
 source=OUT+'/'+label+'.json';io.write(source,dict(inputs=data));out=OUT+'/'+label;assert pipeline(out,source);a=check(out,source);assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['producer_reference_agree'],label
 if refusal:assert a['projection']is None and a['P1']=='NOT_READY',label
 else:
  v=a['projection'];assert v is not None and v['closure_complete']==complete and (a['P1']=='DECLARED_TARGET_DEPENDENCY_CLOSURE')==complete,label
  if codes is not None:assert {x['code'] for x in v['issues']}==set(codes),(label,v['issues'])
 cases.append(dict(label=label,expected_complete=complete,expected_codes=codes,source_refusal=refusal));return a,source

good,goodsource=evaluate('good_linear',inputs([node('a',deps=['b>=2']),node('b','2.0')]),codes=[])
evaluate('cycle',inputs([node('a',deps=['b>=1']),node('b',deps=['a>=1'])]),codes=[])
v,_=evaluate('inactive_branches',inputs([node('a',deps=['missing; extra == "training"','missing; sys_platform == "linux"','old; python_version < "3.2"'])]),codes=[]);assert v['projection']['nodes'][0]['inactive_requirements']==3
evaluate('empty_extra_inequality_active',inputs([node('a',deps=['missing; extra != "training"'])]),False,['MISSING_SELECTED_REGISTRY'])
v,_=evaluate('incompatible_first_no_fallback',inputs([node('a',deps=['b>=2']),node('b','1.0',tier=1),node('b','3.0',tier=2)]),False,['INCOMPATIBLE_SELECTED_VERSION']);assert v['projection']['nodes'][1]['version']=='1.0'
evaluate('planned_priority',inputs([node('a',deps=['b==1']),node('b','1.0'),node('b','3.0',tier=1)]),codes=[])
evaluate('duplicate_first_tier',inputs([node('a',deps=['b>=1']),node('b','1.0',tier=1),node('b','2.0',tier=1)]),False,['AMBIGUOUS_FIRST_TIER'])
evaluate('later_duplicates_ignored',inputs([node('a',deps=['b==1']),node('b','1.0'),node('b','2.0',tier=1),node('b','3.0',tier=1)]),codes=[])
v,_=evaluate('all_incoming_constraints_retained',inputs([node('a',deps=['b>=1','b<2']),node('b','2.0')]),False,['INCOMPATIBLE_SELECTED_VERSION']);assert len(v['projection']['edges'])==2
for label,python,want,codes in [('python_wrong',['>=3.13'],False,['INCOMPATIBLE_REQUIRES_PYTHON']),('python_empty',[''],True,[]),('python_absent',None,True,[]),('python_multiple',['>=3.8','<3.13'],False,['MULTIPLE_REQUIRES_PYTHON']),('python_invalid',['=>3.8'],False,['INVALID_REQUIRES_PYTHON'])]:evaluate(label,inputs([node('a',python=python)]),want,codes)
evaluate('active_extras_unsupported',inputs([node('a',deps=['b[socks]>=1']),node('b')]),False,['UNSUPPORTED_ACTIVE_EXTRAS'])
evaluate('inactive_extras',inputs([node('a',deps=['b[socks]; extra == "training"'])]),codes=[])
evaluate('active_URL_unsupported',inputs([node('a',deps=['b @ https://example.invalid/NEVER_FOLLOWED.whl']),node('b')]),False,['UNSUPPORTED_ACTIVE_URL'])
evaluate('invalid_URL_marker_spacing',inputs([node('a',deps=['b @ https://example.invalid/NEVER_FOLLOWED.whl; sys_platform == "linux"'])]),False,['INVALID_REQUIREMENT'])
evaluate('inactive_URL',inputs([node('a',deps=['b @ https://example.invalid/NEVER_FOLLOWED.whl ; sys_platform == "linux"'])]),codes=[])
evaluate('invalid_requirement',inputs([node('a',deps=['INVALID ???'])]),False,['INVALID_REQUIREMENT'])
v,_=evaluate('local_version_preserved',inputs([node('a',deps=['torch==2.6.0']),node('torch','2.6.0+cu124')]),codes=[]);assert v['projection']['nodes'][1]['version']=='2.6.0+cu124'
evaluate('invalid_selected_version',inputs([node('a','NOPE')]),False,['INVALID_SELECTED_VERSION'])
bad=node('a');bad['headers']['Version']=['2.0'];evaluate('metadata_identity_mismatch',inputs([bad]),False,['METADATA_IDENTITY_MISMATCH'])
evaluate('missing_seed',inputs([]),False,['MISSING_SELECTED_REGISTRY'])
evaluate('global_rowcap',inputs([node('a',deps=['b>=1']*1025),node('b',deps=['a>=1']*1024)]),False,refusal=True)
chain=[node('n'+str(i).zfill(2),deps=[] if i==64 else ['n'+str(i+1).zfill(2)]) for i in range(65)];evaluate('reachable_nodecap',inputs(chain,['n00']),False,refusal=True)
evaluate('registry_cap',inputs([node('n'+str(i)) for i in range(129)]),False,refusal=True)
bad=inputs([node('a')]);bad['environment'].pop('extra');evaluate('missing_explicit_environment_key',bad,False,refusal=True)
stages=[]
for mode in ['good','failed_worker','missing_result','timeout','deadline','corrupt_result','corrupt_source_identity']:
 source=OUT+'/driver_'+mode+'.json';io.write(source,io.read(goodsource));out=OUT+'/stage_'+mode
 def owner(cmd,stem,timeout):
  if mode=='failed_worker':io.write(cmd[-1],dict(SYNTHETIC_collision=True))
  s=io.owned(cmd,stem,.000001 if mode=='timeout' else timeout)
  if mode=='missing_result' and s['returncode']==0:io.local(cmd[-1]).rename(io.local(cmd[-1]+'.preserved'))
  return s
 ticks=iter([0,121,122]) if mode=='deadline' else None;complete=pipeline(out,source,owner=owner,clock=(lambda:next(ticks)) if ticks else time.monotonic)
 if mode in ['corrupt_result','corrupt_source_identity']:
  path=out+'/reference.json' if mode=='corrupt_result' else source;v=io.read(path);io.local(path).rename(io.local(path+'.preserved'))
  if mode=='corrupt_result':v['value']['closure_complete']=False
  else:v['inputs']['seeds']=['SYNTHETIC_MUTATION']
  io.write(path,v)
  try:check(out,source)
  except AssertionError:stages.append(dict(mode=mode,corruption_rejected=True))
  else:raise AssertionError(mode)
 else:
  a=check(out,source);assert (a['P0']=='PASS_SCOPED_PROVENANCE')==complete==(mode=='good');stages.append(dict(mode=mode,complete=complete))
  if mode=='good':assert text(a).isascii()
bad=copy.deepcopy(good);bad['projection']['nodes'][0]['node_issues']=['SYNTHETIC_CAP_'+'X'*20000]
try:text(bad)
except ValueError:cap=True
else:raise AssertionError('derived cap')
old=io.read('results/E865/v1/qualification.json');batch=io.read('results/E865/v1/qualification_batch.json');assert old['status']==batch['status']=='PASS' and len(old['actual_reader_cases'])==5 and len(old['real_owned_process_controls'])==3 and len(batch['release_gate_cases'])==10
io.write(io.BASE+'/qualification_graphs_v2.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,actual_staged_driver_cases=stages,derived_summary_cap_refused=cap,reused_E865_reader5_controls3_gate10_not_fresh=True,reused_qualification_bindings={x:io.sha(x) for x in ['results/E865/v1/qualification.json','results/E865/v1/qualification_batch.json']},actual_source_requirement_evaluation=False,all_owned_children_ended=True));print(json.dumps(dict(status='PASS',graphs=len(cases),stages=len(stages))))
