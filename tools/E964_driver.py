from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E964_io as io
from tools.E918_controller import pack
def validate_claim_flow(config):
 c=io.read(config);assert set(c)=={'window_audit_path','window_audit_SHA256','reading_intent_path','reading_return_path','reading_return_SHA256','frame_paths','ledger_path'}
 a=io.read(c['window_audit_path']);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['window_ready']and io.sha(c['window_audit_path'])==c['window_audit_SHA256']
 assert c['frame_paths']=={r['role']:r['result']for r in a['actors']}
 for p in c['frame_paths'].values():assert io.sha(p)==a['bindings'][p]and io.read(p)['status']=='COMPLETE'
 i=io.read(c['reading_intent_path']);v=io.read(c['reading_return_path']);assert v['status']=='COMPLETE_WINDOW'and v['original_once']is True and i['one_common_window']is True and i['original_once']is True
 assert v['intent_SHA256']==io.sha(c['reading_intent_path'])and v['projection_SHA256']==i['projection_SHA256']==io.sha(i['projection_path'])and i['window_audit_SHA256']==c['window_audit_SHA256']and io.sha(c['reading_return_path'])==c['reading_return_SHA256']and v['projection_scalars']==i['projection_scalars']and v['source_window_scalars']==i['source_window_scalars']
 assert io.read(c['ledger_path'])['reading_return_SHA256']==c['reading_return_SHA256'];return c
def run(phase,config,out,dest,synthetic=False,fault_role='',fault_kind=''):
 assert phase in ['window','claims']
 if synthetic:
  own=R/(io.BASE+'/qualification');assert all(io.local(p).is_relative_to(own)for p in [config,out,dest]);c=io.read(config)
  if phase=='window':assert io.local(c['source_path']).is_relative_to(own)and c['tool_plan_path']=='data/metadata/E964_tool_plan.json'
  else:
   assert all(io.local(p).is_relative_to(own)for p in [c['window_audit_path'],c['reading_intent_path'],c['reading_return_path'],c['ledger_path'],*c['frame_paths'].values()])
   assert io.local(io.read(c['reading_intent_path'])['projection_path']).is_relative_to(own)
 else:
  io.permit();assert config==io.BASE+('/window_config.json'if phase=='window'else'/claim_runtime_config.json')and out==io.BASE+('/window'if phase=='window'else'/claims')and dest==io.BASE+('/window_audit.json'if phase=='window'else'/independent_audit.json')and not fault_role
  if phase=='window':assert io.read(config)==dict(source_path=io.BASE+'/raw/0.json',tool_plan_path='data/metadata/E964_tool_plan.json')
 if phase=='claims':validate_claim_flow(config)
 io.local(out).mkdir(exist_ok=False);before=io.sha(config);actors=[];values=[]
 for role in ['A','B']:
  target=out+'/'+role+'.json';stem=out+'/'+role;cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E964_worker.py',phase,role,config,target];limit=20
  if role==fault_role:
   assert synthetic and fault_kind in ['failure','missing','deadline'];cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E964_control_worker.py',fault_kind];limit=.1 if fault_kind=='deadline'else 20
  t=io.owned(cmd,stem,limit);io.write(stem+'_terminal.json',t);actors.append(dict(role=role,result=target,terminal=stem+'_terminal.json'));assert t['child_ended']
  for label in ['stdout','stderr']:
   raw=t[label+'_raw'];assert io.sha(raw['path'])==raw['sha256']and io.local(raw['path']).stat().st_size==raw['bytes']
  if t['returncode']or t['timeout']or not io.local(target).exists():break
  v=io.read(target);assert v['role']==role and v['phase']==phase and v['pid']==t['child_pid']and v['parent_pid']==t['parent_pid']and v['bindings'][config]==before
  for p,h in v['bindings'].items():assert io.sha(p)==h,p
  values.append(v)
 P0='PASS_SCOPED_PROVENANCE';P1='UNASSESSED';pred=None;secondary=None;metadata=None;ready=False
 if len(values)!=2:P0='PARTIAL_REQUIRED_'+phase.upper()+'_ACTOR'
 elif values[0]['status']!=values[1]['status']:P0='NOT_READY_TECHNICAL_GATE';P1='ACTOR_CONTRACT_DISAGREEMENT'
 elif values[0]['status']=='SOURCE_CONTRACT_REFUSAL':P1='NOT_READY_'+phase.upper()+'_CONTRACT'
 elif phase=='window':
  x,y=[{k:v for k,v in row['result'].items()if k!='role'}for row in values]
  if x!=y:P0='NOT_READY_TECHNICAL_GATE';P1='WINDOW_PROJECTION_DISAGREEMENT'
  else:ready=True;P1='BOUNDED_RECORD_WINDOW_READY_NOT_READ';metadata=dict(projection=x,program_frames_not_independent_witnesses=True)
 else:
  x,y=[v['result']for v in values]
  if x!=y:P0='NOT_READY_TECHNICAL_GATE';P1='CLAIM_CHECKER_DISAGREEMENT'
  else:metadata=x;P0=x['P0'];P1=x['P1'];pred=x['prediction_pass'];secondary=x['secondary_control_prediction_pass']
 assert io.sha(config)==before
 bindings={config:before};bindings.update({p.relative_to(R).as_posix():io.sha(p.relative_to(R))for p in io.local(out).iterdir()if p.is_file()})
 for row in values:bindings.update(row['bindings'])
 if phase=='claims':
  c=io.read(config)
  for p in [c['window_audit_path'],c['reading_intent_path'],c['reading_return_path'],io.read(c['reading_intent_path'])['projection_path']]:bindings[p]=io.sha(p)
 if not synthetic:
  bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({p:io.sha(p)for p in [io.FREEZE,io.BASE+'/launch_permit.json']})
 value=pack([('utc',io.now()),('phase',phase),('P0',P0),('P1',P1),('prediction_pass',pred),('secondary_control_prediction_pass',secondary),('window_ready',ready),('metadata',metadata),('actors',actors),('bindings',bindings),('all_owned_children_ended',all(io.read(v['terminal'])['child_ended']for v in actors)),('one_managed_source_one_human_annotation_not_independent_semantics',True)])
 io.write(dest,value);assert io.read(dest)==value;return value
def conditional_final(window_audit,dest):
 a=io.read(window_audit);assert not a['window_ready'];v=dict(utc=io.now(),phase='conditional_final',P0=a['P0'],P1='UNASSESSED_RECORD_WINDOW_UNAVAILABLE',prediction_pass=None,secondary_control_prediction_pass=None,metadata=None,actors=a['actors'],bindings={**a['bindings'],window_audit:io.sha(window_audit)},all_owned_children_ended=a['all_owned_children_ended'],claims_stage_executed=False);io.write(dest,v);assert io.read(dest)==v;return v
if __name__=='__main__':
 mode,phase,config,out,dest=sys.argv[1:];assert mode in ['synthetic','actual'];run(phase,config,out,dest,synthetic=mode=='synthetic')
