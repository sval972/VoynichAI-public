"""Finite sequential child controller; terminal receipt even on owned deadline."""
from pathlib import Path
import sys,subprocess,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E913_io import read,write,sha,local,now,permit,REG,BASE,RAW
def child(script,args,timeout,output):
    start=time.perf_counter();timed=False
    with local(output+'.stdout').open('xb')as stdout,local(output+'.stderr').open('xb')as stderr:
        process=subprocess.Popen([sys.executable,'-I','-S','-B','-X','utf8',str(local(script))]+args,cwd=R,stdout=stdout,stderr=stderr)
        try:rc=process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:timed=True;process.kill();rc=process.wait(timeout=10)
    row=dict(script=script,args=args,pid=process.pid,returncode=rc,timed_out=timed,
        reaped=process.poll()is not None,seconds=time.perf_counter()-start)
    write(output+'.json',row);return row
def main():
    permit();r=read(REG);local(BASE+'/run').mkdir(exist_ok=False)
    begin=time.monotonic()
    actors=[child('tools/E913_request.py',[],r['request_timeout'],BASE+'/run/request_process')]
    acquired=local(BASE+'/run/acquisition.json')
    if actors[0]['returncode']==0 and acquired.exists()and read(BASE+'/run/acquisition.json')['success']:
        a=read(BASE+'/run/acquisition.json');assert sha(RAW)==a['retained_entity_SHA256']==a['stream_SHA256']
        for role in ['producer','reference']:
            left=100-(time.monotonic()-begin)
            if left<=0:break
            output=BASE+'/run/'+role+'.json'
            process=child('tools/E913_extract.py',[role,RAW,output],min(r['parser_timeout'],left),BASE+'/run/'+role+'_process')
            actors.append(process)
            if process['timed_out']or process['returncode']or not local(output).exists():break
    write(BASE+'/pipeline.json',dict(utc=now(),seconds=time.monotonic()-begin,deadline=100,actors=actors,all_owned_children_ended=all(x['reaped']for x in actors)))
    print('E913 bounded pipeline terminal; no metadata body displayed.')
if __name__=='__main__':main()
