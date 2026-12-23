from pathlib import Path
import sys,subprocess,time,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E901_io import read,write,now,verify,permit,REG,BASE
permit();r=read(REG);out=R/BASE/'run';out.mkdir(exist_ok=False)
actors=[]
for role in ['producer','reference']:
    start=time.perf_counter();timeout=False
    with (out/(role+'.stdout')).open('xb') as stdout,(out/(role+'.stderr')).open('xb') as stderr:
        p=subprocess.Popen([sys.executable,'-I','-S','-B','-X','utf8',str(R/'tools/E901_worker.py'),role],cwd=R,stdout=stdout,stderr=stderr)
        try:rc=p.wait(timeout=r['per_worker_timeout'])
        except subprocess.TimeoutExpired:timeout=True;p.kill();rc=p.wait(timeout=10)
    row=dict(role=role,pid=p.pid,returncode=rc,timed_out=timeout,reaped=p.poll()is not None,seconds=time.perf_counter()-start,receipt_exists=(out/(role+'.json')).exists())
    actors.append(row)
    if timeout or rc or not row['receipt_exists']:break
verify()
write(BASE+'/pipeline.json',dict(utc=now(),actors=actors,all_owned_children_ended=all(x['reaped']for x in actors)))
print('Bounded metadata actors ended; original receipts retained for independent final.')
