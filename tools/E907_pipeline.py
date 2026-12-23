"""Sequential finite actor controller; no parser or content reading."""
from pathlib import Path
import sys,subprocess,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E907_io import read,write,local,now,permit,REG,BASE
def child(script,args,timeout,output):
 start=time.perf_counter();timed=False
 with local(output+'.stdout').open('xb')as stdout,local(output+'.stderr').open('xb')as stderr:
  p=subprocess.Popen([sys.executable,'-I','-S','-B','-X','utf8',str(local(script))]+args,cwd=R,stdout=stdout,stderr=stderr)
  try:rc=p.wait(timeout=timeout)
  except subprocess.TimeoutExpired:timed=True;p.kill();rc=p.wait(timeout=10)
 row=dict(script=script,args=args,pid=p.pid,returncode=rc,timed_out=timed,reaped=p.poll()is not None,seconds=time.perf_counter()-start)
 write(output+'.json',row);return row
def main():
 permit();r=read(REG);local(BASE+'/run').mkdir(exist_ok=False)
 actors=[];receipts=[None,None];started=[];request_complete=True
 for index in [0,1]:
  started.append(index)
  a=child('tools/E907_request.py',[str(index)],r['request_timeout'],BASE+'/run/request'+str(index)+'_process');actors.append(a)
  receipt=BASE+'/run/asset'+str(index)+'/acquisition.json'
  if a['returncode']or a['timed_out']or not local(receipt).exists():request_complete=False;break
  receipts[index]=read(receipt)
  if not receipts[index]['success']:break
 if request_complete:
  inp=BASE+'/run/byte_check_input.json'
  write(inp,dict(expected=r['assets'],receipts=receipts))
  for role in ['producer','reference']:
   a=child('tools/E907_byte_worker.py',[role,inp,BASE+'/run/'+role+'.json'],r['byte_checker_timeout'],BASE+'/run/'+role+'_process');actors.append(a)
   if a['returncode']or a['timed_out']:break
 write(BASE+'/pipeline.json',dict(utc=now(),actors=actors,started_asset_indices=started,
  not_started_asset_indices=[i for i in [0,1]if i not in started],request_stage_complete=request_complete,
  all_owned_children_ended=all(a['reaped']for a in actors)))
 print('E907 byte pipeline terminal; no asset content displayed.')
if __name__=='__main__':main()
