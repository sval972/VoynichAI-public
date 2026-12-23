"""Independent receipt/outcome reconstruction; no controller or pack imports."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E918_io as io
from tools.E917_claims_reference import check
def verify_case(spec,outer,out):
 source=spec['source'];f=io.read(source);expected=spec['expected'];assert io.sha(source)==spec['source_SHA256']
 assert outer['child_ended']and not outer['timeout']and outer['returncode']==expected['controller_returncode']
 assert outer['command'][1:6]==['-I','-S','-B','-X','utf8']and outer['command'][-3:]==['tools/E918_controller.py',source,out]
 originals=[];records=[];stopped=False
 try:normal=check(f['claims'],f['window'],f['tool_raised']);status='COMPLETE'
 except(ValueError,TypeError,KeyError,UnicodeError,OverflowError):normal=None;status='NOT_READY_CONTRACT'
 for role in ['producer','reference']:
  tp=out+'/'+role+'_terminal.json';dest=out+'/'+role+'.json'
  if stopped:assert not io.local(tp).exists()and not io.local(dest).exists();continue
  t=io.read(tp);launch=io.read(out+'/'+role+'_launch.json');mode=f['modes'][role]
  assert t['child_ended']and t['parent_pid']==outer['child_pid']and launch['child_pid']==t['child_pid']
  assert t['command'][-4:]==['tools/E918_worker.py',role,source,dest]and t['command'][1:6]==['-I','-S','-B','-X','utf8']
  assert t['timeout']==(mode=='timeout')and(t['returncode']==0)==(mode not in ['timeout','fail'])
  for kind in ['stdout','stderr']:
   raw=t[kind+'_raw'];assert io.sha(raw['path'])==raw['sha256']and io.local(raw['path']).stat().st_size==raw['bytes']
  records.append(dict(role=role,terminal=tp,output=dest))
  missing=mode in ['timeout','fail','missing'];assert io.local(dest).is_file()==(not missing)
  if missing:stopped=True;continue
  row=io.read(dest);want=dict(normal)if normal is not None else None
  if mode=='disagree':want['prediction_pass']=not want['prediction_pass']
  assert row==dict(role=role,status=status,result=want,input_SHA256=spec['source_SHA256'])
  originals.append(row)
 audit=out+'/audit.json'
 if f['collision']:
  assert not io.local(audit).exists()and len(originals)==2 and originals[0]['result']==originals[1]['result']
  failure=io.read(out+'/failure.json');assert failure['all_owned_children_ended']and failure['code']==expected['P1']
  assert failure['type']==('ValueError'if f['collision']=='pair_list'else'TypeError')
  P0,P1,pred=None,failure['code'],None
 else:
  assert io.local(audit).is_file()and not io.local(out+'/failure.json').exists();a=io.read(audit)
  assert set(a)=={'schema_version','utc','P0','P1','prediction_pass','analysis','limitations','actors','bindings','input_SHA256','controller_pid'}
  assert type(a['schema_version'])is int and a['schema_version']==1 and a['controller_pid']==outer['child_pid']
  assert a['input_SHA256']==spec['source_SHA256']and a['actors']==records
  if len(originals)<2:P0,P1,pred,analysis='PARTIAL_REQUIRED_RETENTION_ACTOR','UNASSESSED',None,None
  elif originals[0]['status']!=originals[1]['status']or originals[0]['result']!=originals[1]['result']:
   P0,P1,pred,analysis='NOT_READY_ACTOR_DISAGREEMENT','UNASSESSED',None,None
  elif normal is None:P0,P1,pred,analysis='PASS_SCOPED_PROVENANCE','NOT_READY_CLAIM_CONTRACT',None,None
  else:P0,P1,pred,analysis='PASS_SCOPED_PROVENANCE',normal['P1'],normal['prediction_pass'],normal
  assert a['P0']==P0 and a['P1']==P1 and a['prediction_pass']is pred and a['analysis']==analysis
  assert a['limitations']==dict(human_semantics_not_independently_certified=True,owned_fixtures_not_source_evidence=True)
  assert 'human_semantics_not_independently_certified'not in a
  required={source}|{p.relative_to(R).as_posix()for p in io.local(out).iterdir()if p.is_file()and p.name!='audit.json'}
  assert set(a['bindings'])==required
  for p,h in a['bindings'].items():assert io.sha(p)==h,p
 assert P0==expected['P0']and P1==expected['P1']and pred is expected['prediction_pass']and io.local(audit).exists()==expected['audit_exists']
 return dict(name=spec['name'],case_P0=P0,case_P1=P1,case_prediction=pred,actors=len(records),all_owned_children_ended=True,
  audit_exists=io.local(audit).exists(),expected_match=True,independent_reconstruction=True)
