from pathlib import Path
import sys,time,os,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E908_io as io,E908_reference as q

def pipeline(out,pdf,xml,owner=io.owned,clock=time.monotonic):
 io.sources(out,pdf,xml);io.local(out).mkdir(exist_ok=False);begin=clock();children=[];technical=False;probe=None
 io.write(out+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),deadline_seconds=180,PDF_source=pdf,XML_source=xml,PDF_sha256=io.sha(pdf),XML_sha256=io.sha(xml)))
 def call(name,command):
  nonlocal technical
  left=180-(clock()-begin)
  if technical or left<=0:technical=True;return None
  s=owner(command,out+'/'+name,min(30,left));children.append(name);io.write(out+'/'+name+'_supervisor.json',s)
  if s['timeout'] or not s['child_ended']:technical=True
  return s
 s=call('probe',[io.PDFINFO,'-enc','UTF-8','-box',str(io.local(pdf))])
 if s is not None and not technical and s['returncode']==0:
  try:probe=q.probe(s['stdout'])
  except (ValueError,TypeError):pass
 if probe is not None:
  call('all_pdfinfo',[io.PDFINFO,'-enc','UTF-8','-f','1','-l',str(probe),'-box',str(io.local(pdf))])
  if not technical:
   s=call('pypdf',[io.BUNDLED,'-X','utf8','tools/E908_metadata_worker.py','pypdf',pdf,out+'/pypdf.json'])
   if s is not None and (s['returncode']!=0 or not io.local(out+'/pypdf.json').is_file()):technical=True
 for mode,exe in [('XML_ET',io.WORKER),('XML_DOM',io.BUNDLED)]:
  if not technical:
   s=call(mode,[exe,'-X','utf8','tools/E908_metadata_worker.py',mode,xml,out+'/'+mode+'.json'])
   if s is not None and (s['returncode']!=0 or not io.local(out+'/'+mode+'.json').is_file()):technical=True
 elapsed=clock()-begin;technical=technical or elapsed>180
 io.write(out+'/summary.json',dict(utc=io.now(),seconds=elapsed,technical_partial=technical,probe_pages=probe,children=children,all_owned_children_ended=all(io.read(out+'/'+n+'_supervisor.json')['child_ended'] for n in children),network_requests=0,page_render_text_or_image_extraction=0))
 return not technical
if __name__=='__main__':print(json.dumps(dict(required_stages_complete=pipeline(io.BASE+'/run',io.PDF,io.XML))))
