from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E921_io as io
from tools.E844_io import owned,WORKER
def extract(source,out,synthetic=False,owner=owned):
 if synthetic:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [source,out])
 else:assert source==io.RAW and out==io.BASE+'/extraction';io.permit()
 io.local(out).mkdir(exist_ok=False);source_hash=io.sha(source);actors=[]
 for role in ['producer','reference']:
  target=out+'/'+role+'.json';t=owner([WORKER,'-I','-S','-B','-X','utf8','tools/E921_extract.py',role,source,target],out+'/'+role,20)
  io.write(out+'/'+role+'_terminal.json',t);actors.append(dict(role=role,result=target,terminal=out+'/'+role+'_terminal.json'))
  if t['returncode']or t['timeout']or not t['child_ended']or not io.local(target).exists():break
 assert io.sha(source)==source_hash
 io.write(out+'/summary.json',dict(utc=io.now(),source=source,source_SHA256=source_hash,controller_pid=os.getpid(),actors=actors,all_owned_children_ended=all(io.read(a['terminal'])['child_ended']for a in actors)))
 return actors
if __name__=='__main__':extract(*sys.argv[1:],synthetic=True)
