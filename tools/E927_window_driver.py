from pathlib import Path
import sys
from datetime import datetime
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E927_io as io
from tools.E844_io import owned,WORKER
from tools.E927_reference import project
from tools.E918_controller import pack
def run(source,out,dest,synthetic=False,owner=owned):
 if synthetic:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [source,out,dest])
 else:io.permit();assert source==io.BASE+'/raw/0.json'and out==io.BASE+'/window_run'and dest==io.BASE+'/window_audit.json'
 io.local(out).mkdir(exist_ok=False);actors=[];outputs=[];h=io.sha(source)
 for role in ['producer','reference']:
  target=out+'/'+role+'.json';stem=out+'/'+role;t=owner([WORKER,'-I','-S','-B','-X','utf8','tools/E927_window_worker.py',role,source,target],stem,20)
  io.write(stem+'_terminal.json',t);actors.append(dict(role=role,result=target,terminal=stem+'_terminal.json'))
  if t['returncode']or t['timeout']or not t['child_ended']or not io.local(target).exists():break
  outputs.append(io.read(target))
 assert io.sha(source)==h
 P0='PASS_SCOPED_PROVENANCE';proj=None
 if len(outputs)!=2:P0='PARTIAL_REQUIRED_RETENTION_ACTOR';P1='UNASSESSED'
 else:
  x,y=outputs;assert x['role']=='producer'and y['role']=='reference'and x['raw_SHA256']==y['raw_SHA256']==h
  if x['status']!=y['status']or x['projection']!=y['projection']:P0='NOT_READY_TECHNICAL_GATE';P1='ACTOR_DISAGREEMENT'
  else:
   proj=x['projection'];P1='NOT_READY_CONTRACT'if proj is None else'SOURCE_TOOL_EXCEPTION'if proj['tool_raised']else'WINDOW_RETAINED_PENDING_READING'
   if proj is not None:assert proj==project(io.read(source),io.read('data/metadata/E927_tool_plan.json')['calls'][0])
 bindings={source:h}
 if not synthetic:
  bindings.update(io.read(io.FREEZE)['bindings'])
  for p in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/tool_intent.json']:bindings[p]=io.sha(p)
 for p in io.local(out).iterdir():
  if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
 v=pack([('utc',io.now()),('P0',P0),('P1',P1),('projection',proj),('actors',actors),('bindings',bindings),('all_owned_children_ended',all(io.read(x['terminal'])['child_ended']for x in actors))]);io.write(dest,v);assert io.read(dest)==v;return v
def actual():
 io.permit();g=io.guard('OP_E927_authorize_call_v1');i=io.read(io.BASE+'/tool_intent.json');e=io.read(io.BASE+'/raw/0.json');call=io.read('data/metadata/E927_tool_plan.json')['calls'][0]
 assert i['exact_args']==call==e['call_args']and i['tool_plan_SHA256']==io.sha('data/metadata/E927_tool_plan.json')
 assert datetime.fromisoformat(e['started_utc'].replace('Z','+00:00'))>datetime.fromisoformat(g['finished_utc'])
 assert sorted(p.name for p in io.local(io.BASE+'/raw').iterdir())==['0.json'];run(io.BASE+'/raw/0.json',io.BASE+'/window_run',io.BASE+'/window_audit.json')
 print('E927 original independent managed window audit retained, not displayed.')
if __name__=='__main__':
 if len(sys.argv)==1:actual()
 else:run(*sys.argv[1:],synthetic=True)
