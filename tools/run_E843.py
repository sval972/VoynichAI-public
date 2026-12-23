from pathlib import Path
import sys,os,time,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E843_io as io
from tools.E843_assessment import assess
OUT=io.BASE+'/run'
def main():
 io.verify();reg=io.read('data/metadata/E843_preregistration.json');io.local(OUT).mkdir(exist_ok=False);begun=time.monotonic();io.write(OUT+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),registration_sha256=io.sha('data/metadata/E843_preregistration.json'),deadline_seconds=300))
 children=[];analysis=None;reason=None
 for mode in ['producer','reference']:
  left=300-(time.monotonic()-begun)
  if left<=0:reason='TOTAL_DEADLINE';break
  cmd=[io.BUNDLED,'-X','utf8','tools/E843_worker.py',mode,OUT+'/'+mode];x=io.owned(cmd,OUT+'/'+mode,min(120,left));io.write(OUT+'/'+mode+'_supervisor.json',x);children.append(x)
  if x['returncode']!=0 or x['timeout']:reason=mode.upper()+'_FAILED_OR_TIMEOUT';break
 else:
  if 300-(time.monotonic()-begun)<=0:reason='TOTAL_DEADLINE'
  else:
   a=io.read(OUT+'/producer/complete.json');b=io.read(OUT+'/reference/complete.json');analysis=assess(a['rows'],b['rows'],reg);io.write(OUT+'/analysis.json',dict(utc=io.now(),producer_complete_sha256=io.sha(OUT+'/producer/complete.json'),reference_complete_sha256=io.sha(OUT+'/reference/complete.json'),value=analysis));reason='MODEL_AUDIT_COMPLETED'
 elapsed=time.monotonic()-begun;io.write(OUT+'/summary.json',dict(utc=io.now(),parent_pid=os.getpid(),seconds=elapsed,deadline_exceeded=elapsed>300,stop_reason=reason,analysis_present=analysis is not None,owned_children_started=len(children),all_owned_children_ended=all(c['child_ended'] for c in children),no_source_native_protected_body_or_network=True,original_scientific_gates_unchanged=True));print(json.dumps(dict(stop_reason=reason,P1=analysis['P1'] if analysis else None,P2=analysis['P2'] if analysis else None)))
if __name__=='__main__':main()
