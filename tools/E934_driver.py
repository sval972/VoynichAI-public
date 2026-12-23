from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E934_io as io
from tools.E934_reference import project
from tools.E918_controller import pack
def run(source,out,dest,mode='actual',fault_role='',fault_kind=''):
 if mode=='actual':io.permit();io.guard('OP_E934_authorize_call_v1');assert source==io.BASE+'/raw/0.json'and out==io.BASE+'/run'and dest==io.BASE+'/independent_audit.json'and not fault_role
 else:assert mode=='qualification'and all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [source,out,dest])
 io.local(out).mkdir(exist_ok=False);actors=[];outputs=[];analysis=None;source_exists=io.local(source).is_file();before=io.sha(source)if source_exists else None
 if source_exists:
  for role in ['A','B']:
   target=out+'/'+role+'.json';stem=out+'/'+role;limit=20;command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E934_worker.py',role,source,target]
   if role==fault_role:
    assert mode=='qualification'and fault_kind in ['failure','missing','deadline'];command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E934_control_worker.py',fault_kind];limit=.1 if fault_kind=='deadline'else 20
   t=io.owned(command,stem,limit);io.write(stem+'_terminal.json',t);actors.append(dict(role=role,result=target,terminal=stem+'_terminal.json'))
   if t['returncode']or t['timeout']or not t['child_ended']or not io.local(target).exists():break
   z=io.read(target);assert z['role']==role and z['pid']==t['child_pid']and z['parent_pid']==t['parent_pid']and z['raw_SHA256']==before;outputs.append(z)
 if not source_exists:P0='PARTIAL_REQUIRED_RETURN_RETENTION';P1='UNASSESSED';pred=None
 elif len(outputs)!=2:P0='PARTIAL_REQUIRED_RETENTION_ACTOR';P1='UNASSESSED';pred=None
 elif outputs[0]['status']!=outputs[1]['status']or json.dumps(outputs[0]['result'],sort_keys=True)!=json.dumps(outputs[1]['result'],sort_keys=True):P0='NOT_READY_TECHNICAL_GATE';P1='ACTOR_DISAGREEMENT';pred=None
 elif outputs[0]['result']is None:P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_CONTRACT';pred=None
 else:
  analysis=outputs[0]['result'];assert analysis==project(io.read(source),io.read('data/metadata/E934_tool_plan.json')['calls'][0],io.read('data/metadata/E934_owned_fixture.json'));P0='PASS_SCOPED_PROVENANCE';P1=analysis['P1'];pred=analysis['prediction_pass']
 bindings={source:before}if source_exists else{}
 if source_exists:assert io.sha(source)==before
 if mode=='actual':
  bindings.update(io.read(io.FREEZE)['bindings'])
  for p in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/tool_intent.json']:bindings[p]=io.sha(p)
  failure=io.BASE+'/retention_failure.json'
  if not source_exists and io.local(failure).exists():bindings[failure]=io.sha(failure)
 for p in io.local(out).iterdir():
  if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
 result=pack([('utc',io.now()),('P0',P0),('P1',P1),('prediction_pass',pred),('analysis',analysis),('actors',actors),('bindings',bindings),('all_owned_children_ended',all(io.read(x['terminal'])['child_ended']for x in actors)),('source_raw_exists',source_exists),('source_free',True),('observer_image_emissions',0),('no_native_source_or_view_admission',True)])
 io.write(dest,result);assert io.read(dest)==result;return result
if __name__=='__main__':
 if len(sys.argv)==1:run(io.BASE+'/raw/0.json',io.BASE+'/run',io.BASE+'/independent_audit.json');print('E934originalowned-return independentfinal retained, no imageemitted.')
 else:run(*sys.argv[1:]);print('E934owned full-driver entry retained.')
