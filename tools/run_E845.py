from pathlib import Path
import sys,os,time,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E845_io as io
from tools.E845_contract import display

def pipeline(rp,out,owner=io.owned,clock=time.monotonic):
 reg=io.parameters(rp);io.local(out).mkdir(exist_ok=False);begin=clock();io.write(out+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),registration_sha256=io.sha(rp),deadline_seconds=180));children=[];reason='TOTAL_DEADLINE';compared=False
 for mode in ['producer','reference']:
  left=180-(clock()-begin)
  if left<=0:break
  x=owner([io.WORKER,'-X','utf8','tools/E845_worker.py',mode,rp,out+'/'+mode],out+'/'+mode,min(60,left));children.append(x);io.write(out+'/'+mode+'_supervisor.json',x)
  if x['returncode']!=0 or x['timeout']:reason=mode.upper()+'_FAILED_OR_TIMEOUT';break
 else:
  if clock()-begin<180:
   try:a=io.read(out+'/producer/complete.json');b=io.read(out+'/reference/complete.json')
   except FileNotFoundError:reason='MISSING_COMPLETE'
   else:
    compared=True;equal=a['rows']==b['rows'];io.write(out+'/comparison.json',dict(utc=io.now(),equal=equal,producer_sha256=io.sha(out+'/producer/complete.json'),reference_sha256=io.sha(out+'/reference/complete.json')));reason='CONTEXTS_AGREE' if equal else 'CONTEXTS_DISAGREE'
    if equal:
     text=display(a['rows'],reg['max_display_scalars']);io.local(out+'/display.txt').open('xb').write(text.encode('utf8'))
 elapsed=clock()-begin;io.write(out+'/summary.json',dict(utc=io.now(),parent_pid=os.getpid(),seconds=elapsed,deadline_exceeded=elapsed>180,stop_reason=reason,comparison_present=compared,owned_children_started=len(children),all_owned_children_ended=all(x['child_ended'] for x in children)));return reason
if __name__=='__main__':io.verify();print(pipeline('data/metadata/E845_preregistration.json',io.BASE+'/run'))
