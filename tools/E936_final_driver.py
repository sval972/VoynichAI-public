from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E936_io as io
from tools.E936_observations_reference import check
from tools.E918_controller import pack
from tools.E936_view_contract import check_a,check_b
def run(preaudit,view_return,observations,out,dest,mode='actual',fault_role='',fault_kind=''):
 if mode=='actual':
  io.permit();assert preaudit==io.BASE+'/pre_view_audit.json'and view_return==io.BASE+'/view/return.json'and observations==io.BASE+'/observations.json'and out==io.BASE+'/obs_run'and dest==io.BASE+'/independent_audit.json'and not fault_role
 else:assert mode=='qualification'and all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [preaudit,view_return,observations,out,dest])
 p=io.read(preaudit);v=io.read(view_return);assert v['status']in ['COMPLETE','PARTIAL','TRUNCATED','NOT_EMITTED'];source_h=io.sha(observations);view_h=io.sha(view_return);io.local(out).mkdir(exist_ok=False);actors=[];values=[];analysis=None
 if mode=='actual':
  for path,h in p['bindings'].items():assert io.sha(path)==h,path
 if p['P0'].startswith('PARTIAL_'):P0=p['P0'];P1='UNASSESSED';pred=second=None
 elif p['P0']!='PASS_SCOPED_PROVENANCE':P0='NOT_READY_TECHNICAL_GATE';P1='PRE_VIEW_NONPASS';pred=second=None
 else:
  if v['status']=='COMPLETE':assert p['ready_for_registered_one_view']is True
  for role in ['A','B']:
   target=out+'/'+role+'.json';stem=out+'/'+role;limit=20;command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E936_obs_worker.py',role,observations,view_return,target]
   if role==fault_role:
    assert mode=='qualification'and fault_kind in ['failure','missing','deadline'];command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E936_control_worker.py',fault_kind];limit=.1 if fault_kind=='deadline'else 20
   t=io.owned(command,stem,limit);io.write(stem+'_terminal.json',t);actors.append(dict(role=role,result=target,terminal=stem+'_terminal.json'))
   if t['returncode']or t['timeout']or not t['child_ended']or not io.local(target).exists():break
   z=io.read(target);assert z['role']==role and z['pid']==t['child_pid']and z['parent_pid']==t['parent_pid']and z['observation_SHA256']==source_h and z['view_return_SHA256']==view_h;values.append(z)
  if len(values)!=2:P0='PARTIAL_REQUIRED_OBSERVATION_ACTOR';P1='UNASSESSED';pred=second=None
  elif values[0]['status']!=values[1]['status']or values[0]['result']!=values[1]['result']:P0='NOT_READY_TECHNICAL_GATE';P1='OBSERVATION_DISAGREEMENT';pred=second=None
  elif values[0]['result']is None:P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_OBSERVATION_CONTRACT';pred=second=None
  else:
   analysis=values[0]['result'];assert analysis==check(io.read(observations),v['status']=='COMPLETE');P0='PASS_SCOPED_PROVENANCE';P1=analysis['P1'];pred=analysis['prediction_pass'];second=analysis['secondary_layout_cue_prediction_pass']
 assert io.sha(observations)==source_h and io.sha(view_return)==view_h
 bindings={preaudit:io.sha(preaudit),view_return:view_h,observations:source_h}
 if mode=='actual':
  bindings.update(p['bindings']);bindings[io.FREEZE]=io.sha(io.FREEZE)
  for item in ['intent.json','capture_receipt.json']:
   path=io.BASE+'/view/'+item
   if io.local(path).is_file():bindings[path]=io.sha(path)
 if v['status']=='COMPLETE':
  ip=io.BASE+'/view/intent.json'if mode=='actual'else v['qualification_intent_path'];cp=io.BASE+'/view/capture_receipt.json'if mode=='actual'else v['qualification_capture_path'];expected_path=io.BASE+'/pixels/crop.png'if mode=='actual'else v['qualification_payload_path']
  if mode=='qualification':assert all(io.local(path).is_relative_to(R/(io.BASE+'/qualification'))for path in [ip,cp,expected_path])
  intent=io.read(ip);capture=io.read(cp);assert v['capture_receipt_SHA256']==io.sha(cp)and v['intent_SHA256']==io.sha(ip)and check_a(p['pixels']['PNG'],intent,capture)and check_b(p['pixels']['PNG'],intent,capture)
  assert intent['payload_path']==expected_path and intent['call_args']==dict(path=str(io.local(expected_path)),detail='original')
  assert io.sha(expected_path)==p['pixels']['PNG']['SHA256']and io.local(expected_path).stat().st_size==p['pixels']['PNG']['bytes'];bindings.update({ip:io.sha(ip),cp:io.sha(cp),expected_path:io.sha(expected_path)})
 for item in io.local(out).iterdir():
  if item.is_file():bindings[item.relative_to(R).as_posix()]=io.sha(item.relative_to(R))
 result=pack([('utc',io.now()),('P0',P0),('P1',P1),('prediction_pass',pred),('secondary_layout_cue_prediction_pass',second),('analysis',analysis),('actors',actors),('bindings',bindings),('all_owned_children_ended',p['all_owned_children_ended']and all(io.read(x['terminal'])['child_ended']for x in actors)),('view_return_status',v['status']),('H006','UNTESTED'),('observer_semantics_not_independently_certified',True)])
 io.write(dest,result);assert io.read(dest)==result;return result
if __name__=='__main__':
 if len(sys.argv)==1:run(io.BASE+'/pre_view_audit.json',io.BASE+'/view/return.json',io.BASE+'/observations.json',io.BASE+'/obs_run',io.BASE+'/independent_audit.json');print('E936 original layout-observation final retained, no semantic certification.')
 else:run(*sys.argv[1:]);print('E936 owned final-driver entry retained.')
