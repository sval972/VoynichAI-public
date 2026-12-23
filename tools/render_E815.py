from pathlib import Path
import sys,json,time,os
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E815_io as io
from tools.E815_render_process import run
RANGES=[[1,8],[98,105]]
def main():
 io.verify();a=io.read(io.BASE+'/geometry_audit.json');assert a['ready']
 g=io.read('logs/storage_resume_2026_10_03/OP_E815_geometry_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
 out=io.BASE+'/render';io.local(out).mkdir(exist_ok=False);io.local(out+'/pages').mkdir();io.write(out+'/start.json',dict(utc=io.now(),fixed_PDF_pages=[1,2,3,4,5,6,7,8,98,99,100,101,102,103,104,105],ranges=RANGES,DPI=216,parent_pid=os.getpid()))
 begun=time.monotonic();children=[];ready=True;stop=None
 for j,(first,last) in enumerate(RANGES):
  left=420-(time.monotonic()-begun)
  if left<=0:ready=False;stop='TOTAL_DEADLINE';break
  command=[io.RENDERER,'-f',str(first),'-l',str(last),'-r','216','-png',str(io.local(io.SOURCE)),str(io.local(out+'/pages/page'))]
  x=run(command,out+f'/renderer_{j:02}',min(180,left),out+'/pages',167772160);io.write(out+f'/supervisor_{j:02}.json',x);children.append(x)
  if x['returncode']!=0 or x['timeout'] or x['output_cap_exceeded']:ready=False;stop='RENDER_FAILED_TIMEOUT_OR_OUTPUT_CAP';break
 files=[dict(path=p.relative_to(io.R).as_posix(),bytes=p.stat().st_size,sha256=io.sha(p.relative_to(io.R).as_posix())) for p in sorted(io.local(out+'/pages').glob('*')) if p.is_file()]
 io.write(out+'/inventory.json',dict(utc=io.now(),files=files));io.write(out+'/summary.json',dict(utc=io.now(),ready=ready and len(files)==16,all_owned_children_ended=all(x['child_ended'] for x in children),rendered_ranges_started=len(children),seconds=time.monotonic()-begun,stop_reason=stop,image_views=0,partial_outputs_unviewed_on_failure=True))
 print(json.dumps(dict(render_ready=ready and len(files)==16,files=len(files),bytes=sum(x['bytes'] for x in files),all_children_ended=all(x['child_ended'] for x in children))))
if __name__=='__main__':main()
