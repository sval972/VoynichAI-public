from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E952_io as io
from tools.E918_controller import pack
from tools.E952_window_A import build as WA
from tools.E952_window_B import build as WB
from tools.E952_claims_B import check as CB
def stdio(t):
 assert t['child_ended']
 for key in ['stdout','stderr']:
  x=t[key+'_raw'];assert io.sha(x['path'])==x['sha256']and io.local(x['path']).stat().st_size==x['bytes']
def validate_claim_flow(config):
 c=io.read(config);audit=io.read(c['window_audit_path']);assert audit['P0']=='PASS_SCOPED_PROVENANCE'and audit['window_ready']is True and c['window_audit_SHA256']==io.sha(c['window_audit_path'])
 expected={x['role']:x['result']for x in audit['actors']};assert set(expected)=={'A','B'}and c['frame_paths']==expected
 for p in expected.values():assert io.sha(p)==audit['bindings'][p]and io.read(p)['status']=='COMPLETE'
 intent=io.read(c['reading_intent_path']);ret=io.read(c['reading_return_path']);assert ret['status']=='COMPLETE_WINDOW'and ret['original_once']is True and intent['original_once']is True and intent['whole_both_windows']is True
 assert ret['intent_SHA256']==io.sha(c['reading_intent_path'])and ret['projection_SHA256']==intent['projection_SHA256']==io.sha(intent['projection_path'])and intent['window_audit_SHA256']==c['window_audit_SHA256']and c['reading_return_SHA256']==io.sha(c['reading_return_path']);return c
def run(phase,config,out,dest,synthetic=False,fault_role='',fault_kind=''):
 assert phase in ['window','claims']
 if synthetic:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [config,out,dest])
 else:
  io.permit();assert config==io.BASE+('/window_config.json'if phase=='window'else'/claim_config.json')and out==io.BASE+('/window'if phase=='window'else'/claims')and dest==io.BASE+('/window_audit.json'if phase=='window'else'/independent_audit.json')and not fault_role
  if phase=='window':
   c=io.read(config);r=io.read(io.REG);old=io.read('results/E951/v1/independent_audit.json');expected={}
   for spec in r['role_sources']:expected[spec['role']]=dict(spec=spec,outline=next(dict(role=x['role'],**x['outline'])for x in old['metadata']['extractor_versions']if x['role']==spec['role']))
   assert c==dict(sources=expected)
 if phase=='claims':validate_claim_flow(config)
 io.local(out).mkdir(exist_ok=False);before=io.sha(config);actors=[];values=[];metadata=None;window_ready=False;P0='PASS_SCOPED_PROVENANCE';P1='UNASSESSED';pred=None;secondary=None
 for role in ['A','B']:
  target=out+'/'+role+'.json';stem=out+'/'+role;cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E952_worker.py',phase,role,config,target];limit=20
  if role==fault_role:
   assert synthetic and fault_kind in ['failure','missing','deadline'];cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E952_control_worker.py',fault_kind];limit=.1 if fault_kind=='deadline'else 20
  t=io.owned(cmd,stem,limit);io.write(stem+'_terminal.json',t);stdio(t);actors.append(dict(role=role,result=target,terminal=stem+'_terminal.json'))
  if t['returncode']or t['timeout']or not io.local(target).exists():break
  v=io.read(target);assert v['phase']==phase and v['role']==role and v['pid']==t['child_pid']and v['parent_pid']==t['parent_pid']and v['bindings'][config]==before and v['status']in ['COMPLETE','SOURCE_CONTRACT_REFUSAL']
  for p,h in v['bindings'].items():assert io.sha(p)==h,p
  if phase=='window'and v['status']=='COMPLETE':
   c=io.read(config)['sources'][role];expected=(WA if role=='A'else WB)(io.local(c['spec']['source_path']).read_bytes(),c['spec'],c['outline']);assert v['result']==expected
  values.append(v)
 if len(values)!=2:P0='PARTIAL_REQUIRED_'+phase.upper()+'_ACTOR'
 elif values[0]['status']!=values[1]['status']:P0='NOT_READY_TECHNICAL_GATE';P1='ACTOR_CONTRACT_DISAGREEMENT'
 elif values[0]['status']=='SOURCE_CONTRACT_REFUSAL':P1='NOT_READY_'+phase.upper()+'_CONTRACT'
 elif phase=='window':metadata=dict(frames={v['role']:v['result']for v in values});window_ready=True;P1='SECTION_WINDOWS_READY_NOT_READ'
 else:
  x,y=[v['result']for v in values]
  if x!=y:P0='NOT_READY_TECHNICAL_GATE';P1='CLAIM_CHECKER_DISAGREEMENT'
  else:
   c=io.read(config);frames={key:io.read(path)['result']for key,path in c['frame_paths'].items()};assert x==CB(io.read(c['ledger_path']),frames);metadata=x;P0=x['P0'];P1=x['P1'];pred=x['prediction_pass'];secondary=x['secondary_TRAIN_prediction_pass']
 assert io.sha(config)==before
 bindings={config:before};bindings.update({p.relative_to(R).as_posix():io.sha(p.relative_to(R))for p in io.local(out).rglob('*')if p.is_file()})
 for v in values:bindings.update(v['bindings'])
 if phase=='claims':
  c=io.read(config)
  for p in [c['window_audit_path'],c['reading_intent_path'],c['reading_return_path'],io.read(c['reading_intent_path'])['projection_path']]:bindings[p]=io.sha(p)
 if not synthetic:
  bindings.update(io.read(io.FREEZE)['bindings'])
  for p in [io.FREEZE,io.BASE+'/launch_permit.json']:bindings[p]=io.sha(p)
 value=pack([('utc',io.now()),('phase',phase),('P0',P0),('P1',P1),('prediction_pass',pred),('secondary_TRAIN_prediction_pass',secondary),('window_ready',window_ready),('metadata',metadata),('actors',actors),('bindings',bindings),('all_owned_children_ended',all(io.read(x['terminal'])['child_ended']for x in actors)),('same_PDF_single_human_semantics_not_independent_truth',True)])
 io.write(dest,value);assert io.read(dest)==value;return value
def unavailable_final(audit,dest):
 a=io.read(audit);assert not a['window_ready'];v=pack([('utc',io.now()),('phase','conditional_final'),('P0',a['P0']),('P1','NOT_READY_SECTION_WINDOWS'),('prediction_pass',None),('secondary_TRAIN_prediction_pass',None),('metadata',None),('actors',a['actors']),('bindings',{**a['bindings'],audit:io.sha(audit)}),('all_owned_children_ended',a['all_owned_children_ended']),('claims_stage_executed',False)]);io.write(dest,v);assert io.read(dest)==v;return v
if __name__=='__main__':
 phase=sys.argv[1];assert phase in ['window','claims'];config=io.BASE+('/window_config.json'if phase=='window'else'/claim_config.json');dest=io.BASE+('/window_audit.json'if phase=='window'else'/independent_audit.json');a=run(phase,config,io.BASE+('/window'if phase=='window'else'/claims'),dest)
 if phase=='window'and not a['window_ready']:unavailable_final(dest,io.BASE+'/independent_audit.json')
 print('E952 original phase audit retained; no body or claims displayed.')
