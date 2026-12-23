from pathlib import Path
import sys,time,os,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E847_io as io
from tools.E847_reference_v2 import pdfinfo,agrees
from tools.E841_render_process import run as render_owned

def pipeline(rp,out,owner=io.owned,render=render_owned,clock=time.monotonic):
 reg=io.read(rp);io.local(out).mkdir(exist_ok=False);io.local(out+'/pages').mkdir();begun=clock();io.write(out+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),registration_sha256=io.sha(rp),deadline_seconds=240));reason='TOTAL_DEADLINE';children=[];ready=False
 def call(command,stem):
  left=240-(clock()-begun)
  if left<=0:return None
  x=owner(command,stem,min(60,left));children.append(x);io.write(stem+'_supervisor.json',x);return x
 x=call([io.BUNDLED,'-X','utf8','tools/E847_geometry_worker.py',rp,out+'/producer_geometry.json'],out+'/geometry')
 if x is not None and x['returncode']==0 and not x['timeout'] and io.local(out+'/producer_geometry.json').exists():
  y=call([io.PDFINFO,'-f','9','-l','14','-box',str(io.local(reg['source_path']))],out+'/pdfinfo')
  if y is not None and y['returncode']==0 and not y['timeout']:
   try:ref=pdfinfo(y['stdout'],reg['fixed_PDF_pages'])
   except ValueError:reason='GEOMETRY_REFERENCE_NOT_READY'
   else:
    prod=io.read(out+'/producer_geometry.json');equal=agrees(prod,ref);io.write(out+'/geometry_audit.json',dict(utc=io.now(),ready=equal,producer=prod,reference=ref));reason='GEOMETRY_DISAGREEMENT'
    if equal:
     left=240-(clock()-begun)
     if left>0:
      command=[io.RENDERER,'-f','9','-l','14','-r','144','-png',str(io.local(reg['source_path'])),str(io.local(out+'/pages/page'))]
      z=render(command,out+'/renderer',min(120,left),out+'/pages',reg['max_compressed_output_bytes']);children.append(z);io.write(out+'/renderer_supervisor.json',z);reason='RENDER_FAILED_TIMEOUT_OR_OUTPUT_CAP'
      if z['returncode']==0 and not z['timeout'] and not z['output_cap_exceeded']:
       k=call([io.BUNDLED,'-X','utf8','tools/E847_png_worker.py',out+'/geometry_audit.json',out+'/pages',out+'/pre_view_audit.json'],out+'/png')
       if k is not None and k['returncode']==0 and not k['timeout'] and io.local(out+'/pre_view_audit.json').exists():ready=io.read(out+'/pre_view_audit.json')['ready'];reason='READY_FOR_FIXED_VIEWS' if ready else 'PNG_NOT_READY'
       else:reason='PNG_REQUIRED_STAGE_FAILED'
  else:reason='GEOMETRY_REFERENCE_FAILED_OR_DEADLINE'
 else:reason='GEOMETRY_PRODUCER_FAILED_MISSING_OR_DEADLINE'
 elapsed=clock()-begun
 if elapsed>240:ready=False;reason='TOTAL_DEADLINE'
 io.write(out+'/summary.json',dict(utc=io.now(),parent_pid=os.getpid(),ready=ready,seconds=elapsed,stop_reason=reason,deadline_exceeded=elapsed>240,owned_children_started=len(children),all_owned_children_ended=all(x['child_ended'] for x in children),partial_outputs_unviewed_on_failure=True));return ready
if __name__=='__main__':io.verify();print(json.dumps(dict(ready=pipeline('data/metadata/E847_preregistration.json',io.BASE+'/work'))))
