from pathlib import Path
import sys,time,os,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E911_io as io,E911_contract as p,E911_reference as q
from tools.E841_render_process import run as render_owned
def pipeline(rp,out,owner=io.owned,render=render_owned,clock=time.monotonic):
 reg=io.registration(rp,out);io.local(out).mkdir();io.local(out+'/pages').mkdir();begin=clock();children=[];ready=False;reason='TOTAL_DEADLINE'
 io.write(out+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),registration_sha256=io.sha(rp),deadline_seconds=150))
 try:a=p.plan(reg);b=q.plan(reg);assert a==b
 except (ValueError,AssertionError):reason='GEOMETRY_NOT_READY'
 else:
  io.write(out+'/geometry.json',dict(utc=io.now(),producer=a,reference=b,ready=True));left=150-(clock()-begin)
  if left>0:
   command=[io.RENDERER,'-f','25','-l','32','-r','144','-png',str(io.local(reg['source_path'])),str(io.local(out+'/pages/page'))]
   s=render(command,out+'/renderer',min(90,left),out+'/pages',reg['max_compressed_bytes']);io.write(out+'/renderer_supervisor.json',s);children.append(s);reason='RENDER_FAILED_TIMEOUT_OR_CAP'
   if s['returncode']==0 and not s['timeout'] and not s['output_cap_exceeded']:
    left=150-(clock()-begin)
    if left>0:
     t=owner([io.BUNDLED,'-X','utf8','tools/E911_png_worker.py',rp,out],out+'/png',min(30,left));io.write(out+'/png_supervisor.json',t);children.append(t);reason='PNG_REQUIRED_STAGE_FAILED_MISSING'
     if t['returncode']==0 and not t['timeout'] and io.local(out+'/pre_view_audit.json').is_file():ready=io.read(out+'/pre_view_audit.json')['ready'];reason='READY_FIXED_VIEWS' if ready else 'PNG_NOT_READY'
 elapsed=clock()-begin
 if elapsed>150:ready=False;reason='TOTAL_DEADLINE'
 io.write(out+'/summary.json',dict(utc=io.now(),seconds=elapsed,ready=ready,stop_reason=reason,children=len(children),all_owned_children_ended=all(x['child_ended'] for x in children),network_OCR_text_extraction_model_native=0));return ready
if __name__=='__main__':print(json.dumps(dict(ready=pipeline(io.REG,io.BASE+'/work'))))
