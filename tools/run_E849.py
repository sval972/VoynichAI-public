from pathlib import Path
import sys,time,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E849_io as io
io.verify();out=io.BASE+'/run';io.local(out).mkdir(exist_ok=False);begin=time.monotonic();io.write(out+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),deadline_seconds=120));children=[];complete=True
for mode in ['producer','reference']:
 left=120-(time.monotonic()-begin)
 if left<=0:complete=False;break
 x=io.owned([io.WORKER,'-X','utf8','tools/E849_worker.py',mode,io.SOURCE,out+'/'+mode+'.json'],out+'/'+mode,min(30,left));io.write(out+'/'+mode+'_supervisor.json',x);children.append(x)
 if x['returncode']!=0 or x['timeout']:complete=False;break
elapsed=time.monotonic()-begin;io.write(out+'/summary.json',dict(utc=io.now(),seconds=elapsed,complete=complete and elapsed<=120,all_owned_children_ended=all(x['child_ended'] for x in children),children=len(children),network_requests=0));print('Offline pipeline ended')
