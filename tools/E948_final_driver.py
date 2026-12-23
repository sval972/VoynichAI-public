from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E948_io as io
from tools.E948_audit import audit
from tools.E918_controller import pack

def run(source,out,dest,mode='actual',fault_role='',fault_mode=''):
 if mode=='actual':
  io.permit();assert source=='data/metadata/E948_main_spec.json'and out==io.BASE+'/run'and dest==io.BASE+'/independent_audit.json'and not fault_role and not fault_mode
 else:assert mode=='qualification'and all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [source,out,dest])
 before=io.sha(source);io.local(out).mkdir(exist_ok=False);actors=[];outputs=[];analysis=None
 for role in ['A','B']:
  target=out+'/'+role+'.json';stem=out+'/'+role;timeout=60
  command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E948_worker.py',role,source,target,mode]
  if fault_role in [role,'BOTH']:
   assert mode=='qualification'and fault_mode in ['failure','missing','deadline','caught_exception']
   if fault_mode=='caught_exception':command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E948_fixture_exception_worker.py',role,source,target]
   else:command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E948_control_worker.py',fault_mode];timeout=.1 if fault_mode=='deadline'else 20
  t=io.owned(command,stem,timeout);io.write(stem+'_terminal.json',t);actors.append(dict(role=role,result=target,terminal=stem+'_terminal.json'))
  if t['returncode']or t['timeout']or not t['child_ended']or not io.local(target).exists():break
  value=io.read(target);assert value['role']==role and value['pid']==t['child_pid']and value['parent_pid']==t['parent_pid']and value['source_SHA256']==before;outputs.append(value)
 if len(outputs)!=2:P0,P1,pred='PARTIAL_REQUIRED_COMPONENT_ACTOR','UNASSESSED',None
 elif outputs[0]['status']!=outputs[1]['status']:P0,P1,pred='NOT_READY_ACTOR_DISAGREEMENT','UNASSESSED',None
 elif outputs[0]['status']in ['REFUSED','EXCEPTION']:
  P0,P1,pred='PASS_SCOPED_PROVENANCE','NOT_READY_CONTRACT',None;analysis=dict(actor_reported_exception=outputs[0]['status']=='EXCEPTION')
 else:
  assert outputs[0]['status']=='COMPLETE'
  try:analysis=audit(io.read(source),outputs[0]['result'],outputs[1]['result'])
  except(ValueError,TypeError,KeyError,IndexError)as error:
   P0,P1,pred='NOT_READY_CERTIFICATE_OR_ACTOR_DISAGREEMENT','UNASSESSED',None;analysis=dict(error_type=type(error).__name__,reason=str(error))
  else:
   pred=analysis['prediction_pass'];P0='PASS_SCOPED_PROVENANCE';P1='EXACT_COMPONENT_EXTREMA_VERIFIED'if pred else'EXACT_COMPONENT_EXTREMA_CONTRADICTED'
 assert io.sha(source)==before
 bindings={source:before}
 if mode=='actual':
  bindings.update(io.read(io.FREEZE)['bindings']);bindings[io.FREEZE]=io.sha(io.FREEZE);bindings[io.BASE+'/launch_permit.json']=io.sha(io.BASE+'/launch_permit.json')
 for p in io.local(out).iterdir():
  if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
 value=pack([('utc',io.now()),('P0',P0),('P1',P1),('prediction_pass',pred),('analysis',analysis),('actors',actors),('bindings',bindings),('all_owned_children_ended',all(io.read(x['terminal'])['child_ended']for x in actors)),('source_free',True),('independence_limit','Separate algorithms/processes, shared agent/runtime/OS; no physical calibration or historical reader.')])
 io.write(dest,value);assert io.read(dest)==value;return value

if __name__=='__main__':
 if len(sys.argv)==1:run('data/metadata/E948_main_spec.json',io.BASE+'/run',io.BASE+'/independent_audit.json');print('Original E948 finite-universe final retained; no physical source claim.')
 else:run(*sys.argv[1:]);print('E948 qualified whole final-driver entry retained.')
