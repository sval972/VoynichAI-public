from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E919_io as io
from tools.E919_geometry import plan as A
from tools.E919_geometry_reference import plan as B,agree
from tools.E841_render_process import run as renderer
def run(source,out,synthetic=False,owner=io.owned,render=renderer):
 io.allowed(source,out,synthetic);io.local(out).mkdir();io.local(out+'/pages').mkdir();stages=[];ready=False;state='PARTIAL_REQUIRED_STAGE'
 source_hash=io.sha(source);io.write(out+'/start.json',dict(utc=io.now(),source=source,source_SHA256=source_hash,parent_pid=os.getpid(),SYNTHETIC=synthetic))
 def child(label,cmd,timeout):
  t=owner(cmd,out+'/'+label,timeout);io.write(out+'/'+label+'_terminal.json',t);stages.append(dict(label=label,terminal=out+'/'+label+'_terminal.json'));return t['returncode']==0 and not t['timeout']and t['child_ended']
 ok=child('pypdf',[io.BUNDLED,'-B','-X','utf8','tools/E919_pdf_worker.py',source,out+'/pypdf.json'],20)
 if ok and io.local(out+'/pypdf.json').exists():
  a=io.read(out+'/pypdf.json')
  if not a['ready']:state='NOT_READY_PDF_CONTRACT'
  elif child('pdfinfo',[io.PDFINFO,'-f','1','-l','4','-box',str(io.local(source))],20):
   try:
    text=io.local(out+'/pdfinfo_stdout.bin').read_bytes()
    if len(text)>65536:raise ValueError('metadata cap')
    p=A(a['value']);q=B(text.decode('utf8',errors='strict'))
    if not agree(p,q):raise ValueError('geometry mismatch')
   except(ValueError,KeyError,TypeError,UnicodeError,OverflowError):state='NOT_READY_PDF_CONTRACT'
   else:
    io.write(out+'/geometry.json',dict(producer=p,reference=q,ready=True))
    t=render([io.RENDERER,'-f','1','-l','4','-r','144','-png',str(io.local(source)),str(io.local(out+'/pages/page'))],out+'/renderer',60,out+'/pages',24*2**20)
    io.write(out+'/renderer_terminal.json',t);stages.append(dict(label='renderer',terminal=out+'/renderer_terminal.json'))
    if t['returncode']==0 and not t['timeout']and not t['output_cap_exceeded']and t['child_ended']:
     if child('png',[io.BUNDLED,'-B','-X','utf8','tools/E919_png_worker.py',out],20)and io.local(out+'/frames.json').exists():
      ready=io.read(out+'/frames.json')['ready'];state='READY_FIXED_VIEWS'if ready else'NOT_READY_FRAME_CONTRACT'
 assert io.sha(source)==source_hash
 io.write(out+'/summary.json',dict(utc=io.now(),ready=ready,state=state,stages=stages,all_owned_children_ended=all(io.read(x['terminal'])['child_ended']for x in stages),source_SHA256=source_hash))
 return ready
if __name__=='__main__':run(io.RAW,io.BASE+'/work')
