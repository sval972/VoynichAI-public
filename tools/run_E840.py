from pathlib import Path
import os,sys,time,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E840_io as io
from tools.E840_contract import compare
OUT=io.BASE+'/run'
def main():
 io.verify();io.local(OUT).mkdir(exist_ok=False);reg=io.read('data/metadata/E840_preregistration.json');start=time.monotonic();io.write(OUT+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),source_sha256=reg['source_sha256'],deadline_seconds=90))
 children=[];result=None;reason=None
 for mode in ['producer','reference']:
  left=90-(time.monotonic()-start)
  if left<=0:reason='TOTAL_DEADLINE';break
  command=[io.BUNDLED,'-X','utf8','tools/E840_worker.py',mode,reg['source_path'],OUT+'/'+mode+'.json']
  child=io.owned(command,OUT+'/'+mode,min(30,left));io.write(OUT+'/'+mode+'_supervisor.json',child);children.append(child)
  if child['returncode']!=0 or child['timeout']:reason=mode.upper()+'_FAILED_OR_TIMEOUT';break
 else:
  if 90-(time.monotonic()-start)<=0:reason='TOTAL_DEADLINE'
  else:result=compare(io.read(OUT+'/producer.json')['value'],io.read(OUT+'/reference.json')['value']);reason='METADATA_COMPARISON_COMPLETED'
 elapsed=time.monotonic()-start
 io.write(OUT+'/summary.json',dict(utc=io.now(),parent_pid=os.getpid(),seconds=elapsed,deadline_exceeded=elapsed>90,stop_reason=reason,comparison=result,owned_children_started=len(children),all_owned_children_ended=all(x['child_ended'] for x in children),no_body_text_image_or_network_request=True))
 print(json.dumps(dict(stop_reason=reason,children=len(children),P1=result['P1'] if result else None,seconds=elapsed)))
if __name__=='__main__':main()
