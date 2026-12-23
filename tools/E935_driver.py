from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E935_io as io
from tools.E935_reference import project
from tools.E918_controller import pack
def run(source,out,dest,mode='actual',fault_role='',fault_kind=''):
 r=io.read(io.REG)
 if mode=='actual':io.permit();assert source==r['source_raw']and out==io.BASE+'/run'and dest==io.BASE+'/independent_audit.json'and not fault_role
 else:assert mode=='qualification'and all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [source,out,dest])
 io.local(out).mkdir(exist_ok=False);actors=[];values=[];analysis=None;exists=io.local(source).is_file();before=io.sha(source)if exists else None
 if exists:
  for role in ['A','B']:
   target=out+'/'+role+'.json';stem=out+'/'+role;limit=20;command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E935_worker.py',role,source,target]
   if role==fault_role:assert mode=='qualification'and fault_kind in ['failure','missing','deadline'];command=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E934_control_worker.py',fault_kind];limit=.1 if fault_kind=='deadline'else 20
   t=io.owned(command,stem,limit);io.write(stem+'_terminal.json',t);actors.append(dict(role=role,result=target,terminal=stem+'_terminal.json'))
   if t['returncode']or t['timeout']or not t['child_ended']or not io.local(target).exists():break
   value=io.read(target);assert value['pid']==t['child_pid']and value['parent_pid']==t['parent_pid']and value['raw_SHA256']==before and value['role']==role;values.append(value)
 if not exists:P0='PARTIAL_REQUIRED_RETAINED_INPUT';P1='UNASSESSED';pred=None
 elif len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR';P1='UNASSESSED';pred=None
 elif values[0]['status']!=values[1]['status']or json.dumps(values[0]['result'],sort_keys=True)!=json.dumps(values[1]['result'],sort_keys=True):P0='NOT_READY_TECHNICAL_GATE';P1='ACTOR_DISAGREEMENT';pred=None
 elif values[0]['result']is None:P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_CONTRACT';pred=None
 else:
  analysis=values[0]['result'];assert analysis==project(io.read(source),io.read(r['tool_plan'])['calls'][0],io.read(r['fixture_metadata']));P0='PASS_SCOPED_PROVENANCE';P1=analysis['P1'];pred=analysis['prediction_pass']
 bindings={source:before}if exists else{}
 if exists:assert io.sha(source)==before
 if mode=='actual':
  bindings.update(io.read(io.FREEZE)['bindings'])
  for p in [io.FREEZE,io.BASE+'/launch_permit.json']:bindings[p]=io.sha(p)
 for p in io.local(out).iterdir():
  if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
 result=pack([('utc',io.now()),('P0',P0),('P1',P1),('prediction_pass',pred),('analysis',analysis),('actors',actors),('bindings',bindings),('all_owned_children_ended',all(io.read(a['terminal'])['child_ended']for a in actors)),('source_free',True),('new_tool_calls',0),('observer_image_emissions',0),('no_native_view_permission',True)])
 io.write(dest,result);assert io.read(dest)==result;return result
if __name__=='__main__':
 if len(sys.argv)==1:run(io.read(io.REG)['source_raw'],io.BASE+'/run',io.BASE+'/independent_audit.json');print('E935 originalofflinefinal retained; no new tool or source view.')
 else:run(*sys.argv[1:])
