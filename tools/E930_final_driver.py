from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E930_io as io
from tools.E930_audit import audit
from tools.E918_controller import pack
def run(source,expected,out,dest,mode='actual',fault_role='',fault_mode=''):
 if mode=='actual':
  io.permit();assert source=='data/metadata/E930_owned_model.json'and expected=='data/metadata/E930_expected_minima.json'and out==io.BASE+'/run'and dest==io.BASE+'/independent_audit.json'and not fault_role and not fault_mode
 else:
  assert mode=='qualification'and all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [source,expected,out,dest])
 source_h=io.sha(source);expected_h=io.sha(expected);io.local(out).mkdir(exist_ok=False);actors=[];outputs=[];analysis=None
 for role in ['A','B']:
  target=out+'/'+role+'.json';stem=out+'/'+role
  command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E930_worker.py',role,source,target,mode];timeout=20
  if role==fault_role:
   assert mode=='qualification'and fault_mode in ['failure','missing','deadline'];command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E930_control_worker.py',fault_mode];timeout=0.1 if fault_mode=='deadline'else 20
  t=io.owned(command,stem,timeout);io.write(stem+'_terminal.json',t);actors.append(dict(role=role,result=target,terminal=stem+'_terminal.json'))
  if t['returncode']or t['timeout']or not t['child_ended']or not io.local(target).exists():break
  value=io.read(target);assert value['role']==role and value['pid']==t['child_pid']and value['parent_pid']==t['parent_pid']and value['source_SHA256']==source_h;outputs.append(value)
 if len(outputs)!=2:P0='PARTIAL_REQUIRED_MODEL_ACTOR';P1='UNASSESSED';pred=None
 elif outputs[0]['status']!=outputs[1]['status']:P0='NOT_READY_TECHNICAL_GATE';P1='CONTRACT_DISAGREEMENT';pred=None
 elif outputs[0]['status']=='REFUSED':P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_MODEL_CONTRACT';pred=None
 else:
  analysis=audit(io.read(source),outputs[0]['result'],outputs[1]['result'],outputs[1]['certificates'],io.read(expected));pred=analysis['prediction_pass'];P0='PASS_SCOPED_PROVENANCE';P1='EXACT_MODEL_PREDICTIONS_MATCH'if pred else'EXACT_MODEL_PREDICTIONS_CONTRADICTED'
 assert io.sha(source)==source_h and io.sha(expected)==expected_h
 bindings={source:source_h,expected:expected_h}
 if mode=='actual':bindings.update(io.read(io.FREEZE)['bindings']);bindings[io.FREEZE]=io.sha(io.FREEZE);bindings[io.BASE+'/launch_permit.json']=io.sha(io.BASE+'/launch_permit.json')
 for p in io.local(out).iterdir():
  if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
 value=pack([('utc',io.now()),('P0',P0),('P1',P1),('prediction_pass',pred),('analysis',analysis),('actors',actors),('bindings',bindings),('all_owned_children_ended',all(io.read(x['terminal'])['child_ended']for x in actors)),('source_free',True),('independence_limit','Separate algorithms and fresh processes share one agent, runtime, OS and owned model; no independent human or physical source truth.')])
 io.write(dest,value);assert io.read(dest)==value;return value
if __name__=='__main__':
 if len(sys.argv)==1:run('data/metadata/E930_owned_model.json','data/metadata/E930_expected_minima.json',io.BASE+'/run',io.BASE+'/independent_audit.json');print('E930 original complete finite-model final retained; no physical-source claim.')
 else:run(*sys.argv[1:]);print('E930 qualified full final-driver entry retained.')
