from pathlib import Path
import sys,os,time
from fractions import Fraction as F
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E844_io as io
from tools.E844_assessment import assess

def pipeline(regpath,out,uniform,owner=io.owned,clock=time.monotonic):
 reg=io.read(regpath);io.local(out).mkdir(exist_ok=False);begin=clock();io.write(out+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),registration_sha256=io.sha(regpath),deadline_seconds=300))
 children=[];result=None;reason='TOTAL_DEADLINE'
 for mode in ['producer','reference']:
  left=300-(clock()-begin)
  if left<=0:break
  cmd=[io.WORKER,'-X','utf8','tools/E844_worker.py',mode,regpath,out+'/'+mode];x=owner(cmd,out+'/'+mode,min(120,left));io.write(out+'/'+mode+'_supervisor.json',x);children.append(x)
  if x['returncode']!=0 or x['timeout']:reason=mode.upper()+'_FAILED_OR_TIMEOUT';break
 else:
  if clock()-begin<300:
   try:a=io.read(out+'/producer/complete.json');b=io.read(out+'/reference/complete.json')
   except FileNotFoundError:reason='MISSING_COMPLETE'
   else:
    result=assess(a['rows'],b['rows'],reg,uniform);io.write(out+'/analysis.json',dict(utc=io.now(),value=result,producer_complete_sha256=io.sha(out+'/producer/complete.json'),reference_complete_sha256=io.sha(out+'/reference/complete.json')));reason='CONTROL_COMPLETED'
 elapsed=clock()-begin;io.write(out+'/summary.json',dict(utc=io.now(),parent_pid=os.getpid(),seconds=elapsed,deadline_exceeded=elapsed>300,stop_reason=reason,analysis_present=result is not None,owned_children_started=len(children),all_owned_children_ended=all(x['child_ended'] for x in children)))
 return result

def uniform():
 rows=io.read('results/E843/v1/run/producer/complete.json')['rows'];x=next(x for x in rows if x['m']==26 and x['n']==40000)
 from decimal import Decimal
 return F(Decimal(x['expected_window_count']))
if __name__=='__main__':
 io.verify();a=pipeline('data/metadata/E844_preregistration.json',io.BASE+'/run',uniform());print(a['P1'] if a else 'PARTIAL')
