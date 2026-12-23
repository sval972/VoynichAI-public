from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E960_io as io
from tools.E918_controller import pack
def run(frame,out,dest,mode='actual',fault_role='',fault_kind=''):
 if mode=='actual':io.permit();assert frame==io.BASE+'/raw/frame.json'and out==io.BASE+'/run'and dest==io.BASE+'/independent_audit.json'and not fault_role
 else:assert mode=='qualification'and all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [frame,out,dest])
 before=io.sha(frame);io.local(out).mkdir(exist_ok=False);actors=[];values=[];analysis=None
 for role in ['A','B']:
  target=out+'/'+role+'.json';stem=out+'/'+role;cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E960_worker.py',role,frame,target,mode];limit=20
  if role==fault_role:assert mode=='qualification'and fault_kind in ['failure','missing','deadline'];cmd=[io.WORKER,'-I','-S','-B','-X','utf8','tools/E960_control_worker.py',fault_kind];limit=.1 if fault_kind=='deadline'else 20
  t=io.owned(cmd,stem,limit);io.write(stem+'_terminal.json',t);actors.append(dict(role=role,result=target,terminal=stem+'_terminal.json'));assert t['child_ended']
  for label in ['stdout','stderr']:
   z=t[label+'_raw'];assert io.sha(z['path'])==z['sha256']and io.local(z['path']).stat().st_size==z['bytes']
  if t['returncode']or t['timeout']or not io.local(target).exists():break
  v=io.read(target);assert v['role']==role and v['pid']==t['child_pid']and v['parent_pid']==t['parent_pid']and v['frame_SHA256']==before;values.append(v)
 P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_CONTRACT';pred=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_CODE_IDENTITY_ACTOR'
 elif values[0]['status']!=values[1]['status']or values[0]['result']!=values[1]['result']:P0='NOT_READY_ACTOR_DISAGREEMENT'
 elif values[0]['status']=='COMPLETE':analysis=values[0]['result'];pred=analysis['prediction_pass'];P1='NOT_READY_CONTRACT'if pred is None else'RECORDED_CODE_SNAPSHOT_MATCH'if pred else'RECORDED_CODE_SNAPSHOT_MISMATCH'
 assert io.sha(frame)==before;bindings={frame:before}
 for folder in [io.local(frame).parent,io.local(out)]:bindings.update({p.relative_to(R).as_posix():io.sha(p.relative_to(R))for p in folder.iterdir()if p.is_file()})
 if mode=='actual':bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({p:io.sha(p)for p in [io.FREEZE,io.BASE+'/launch_permit.json']})
 v=pack([('utc',io.now()),('P0',P0),('P1',P1),('prediction_pass',pred),('analysis',analysis),('actors',actors),('bindings',bindings),('all_owned_children_ended',all(io.read(x['terminal'])['child_ended']for x in actors)),('independence_limit','Separate map parsers and byte checks; shared agent/runtime/hash/OS/common repository frame, not historical execution or physical truth.')]);io.write(dest,v);assert io.read(dest)==v;return v
if __name__=='__main__':run(*sys.argv[1:]);print('E960 complete code-identity final retained; no corpus replay.')
