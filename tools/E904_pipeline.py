from pathlib import Path
import sys
import subprocess
import time
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
from tools.E904_io import read,write,local,now,permit,REG,BASE,verify
def child(script,args,timeout,output):
    started=time.perf_counter()
    timed=False
    with local(output+'.stdout').open('xb') as stdout,local(output+'.stderr').open('xb') as stderr:
        process=subprocess.Popen([sys.executable,'-I','-S','-B','-X','utf8',str(local(script))]+args,cwd=R,stdout=stdout,stderr=stderr)
        try:
            rc=process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed=True
            process.kill(); rc=process.wait(timeout=10)
    record=dict(script=script,args=args,pid=process.pid,returncode=rc,timed_out=timed,
        reaped=process.poll() is not None,seconds=time.perf_counter()-started)
    write(output+'.json',record)
    return record
def main():
    permit()
    reg=read(REG)
    local(BASE+'/run').mkdir(exist_ok=False)
    actors=[]
    for role in ['producer','reference']:
        out=BASE+'/run/'+role+'.json'
        p=child('tools/E904_worker.py',[role,'actual',REG,out],reg['worker_timeout'],BASE+'/run/'+role+'_process')
        p['receipt_exists']=local(out).is_file()
        actors.append(p)
        if p['returncode'] or p['timed_out'] or not p['receipt_exists']:
            break
    verify()
    write(BASE+'/pipeline.json',dict(utc=now(),actors=actors,
        all_owned_children_ended=all(p['reaped'] for p in actors)))
    print('E904 bounded retained-score pipeline terminal; no source/model/native use.')
if __name__=='__main__':
    main()
