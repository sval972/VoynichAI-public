from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E937_io as io
from tools.E844_io import owned,WORKER
def extract(source,out,synthetic=False,owner=owned,fault_role='',fault_kind=''):
 if synthetic:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [source,out])
 else:assert source==io.RAW and out==io.BASE+'/extraction'and not fault_role;io.permit()
 io.local(out).mkdir(exist_ok=False);source_hash=io.sha(source);actors=[]
 for role in ['producer','reference']:
  target=out+'/'+role+'.json';command=[WORKER,'-I','-S','-B','-X','utf8','tools/E937_extract.py',role,source,target];limit=20
  if role==fault_role:
   assert synthetic and fault_kind in ['failure','missing','deadline'];command=[WORKER,'-I','-S','-B','-X','utf8','tools/E937_control_worker.py',fault_kind];limit=.1 if fault_kind=='deadline'else 20
  t=owner(command,out+'/'+role,limit)
  io.write(out+'/'+role+'_terminal.json',t);actors.append(dict(role=role,result=target,terminal=out+'/'+role+'_terminal.json'))
  if t['returncode']or t['timeout']or not t['child_ended']or not io.local(target).exists():break
 assert io.sha(source)==source_hash
 io.write(out+'/summary.json',dict(utc=io.now(),source=source,source_SHA256=source_hash,controller_pid=os.getpid(),actors=actors,qualification_fault=dict(role=fault_role,kind=fault_kind)if fault_role else None,all_owned_children_ended=all(io.read(a['terminal'])['child_ended']for a in actors)))
 return actors
if __name__=='__main__':extract(*sys.argv[1:],synthetic=True)
