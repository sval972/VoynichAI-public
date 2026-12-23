from pathlib import Path
import sys,json,copy,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E909_io as io,E909_contract as p,E909_reference as q
from tools.run_E909 import pipeline
from tools.E909_verify import work,observations
from tools.E841_render_process import run as render_owned
OUT=io.BASE+'/qualification';io.local(OUT).mkdir(parents=True);reg=io.read(io.REG);sr={**reg,'SYNTHETIC':True,'source_path':'results/E847/v1/qualification/v2/count_20.pdf','expected_PDF_page_count':20,'PDF_geometry_producer':'results/E908/v1/qualification/v2/actual_20/pypdf.json','PDF_geometry_reference':'results/E908/v1/qualification/v2/actual_20/all_pdfinfo_stdout.bin','bindings':{}};rp=OUT+'/registration.json';io.write(rp,sr);cases=[];stages=[]
assert p.plan(sr)==q.plan(sr);cases.append('independent-exact-pixel-plan')
for key,value in [('DPI',True),('DPI',216),('fixed_PDF_pages',[1,2]),('expected_PDF_page_count',21)]:
 bad={**sr,key:value}
 for f in [p.plan,q.plan]:
  try:f(bad)
  except (ValueError,IndexError):pass
  else:raise AssertionError('bad plan')
 cases.append('plan-refusal-'+key+str(value))
for label in ['good','renderer_failed','png_failed','missing_png_audit','corrupt_PNG','deadline']:
 out=OUT+'/stage_'+label
 def render(cmd,stem,timeout,folder,cap):
  if label=='renderer_failed':io.local(folder+'/page-01.png').mkdir()
  s=render_owned(cmd,stem,timeout,folder,cap)
  if label=='corrupt_PNG':
   path=folder+'/page-01.png';io.local(path).rename(io.local(out+'/original_page01.png'));io.local(path).write_bytes(b'corrupt PNG')
  return s
 def owner(cmd,stem,timeout):
  if label=='png_failed':io.write(out+'/pre_view_audit.json',dict(SYNTHETIC_output_collision=True))
  s=io.owned(cmd,stem,timeout)
  if label=='missing_png_audit' and s['returncode']==0:io.local(out+'/pre_view_audit.json').rename(io.local(out+'/preserved_pre_view.json'))
  return s
 ticks=iter([0,151,152]) if label=='deadline' else None
 ready=pipeline(rp,out,owner=owner,render=render,clock=(lambda:next(ticks)) if ticks else time.monotonic);a=work(rp,out);assert ready==a['ready']==(label=='good');stages.append(label)
good=OUT+'/stage_good';first=good+'/pages/page-01.png';pixels=work(rp,good)['pages'][0]['pixels'];assert p.png(first,pixels)==q.png(first,pixels);cases.append('actual-Poppler-Pillow-independent-PNG-CRC-rowlength')
raw=io.local(first).read_bytes()
for label,bad in [('signature',b'X'+raw[1:]),('CRC',raw[:29]+bytes([raw[29]^1])+raw[30:]),('truncated',raw[:-1]),('trailing',raw+b'X')]:
 path=OUT+'/bad_'+label+'.png';io.local(path).write_bytes(bad)
 try:q.png(path,pixels)
 except ValueError:cases.append('PNG-reject-'+label)
 else:raise AssertionError(label)
o=dict(PDF_page=1,view_status='COMPLETE',printed_page_labels=[],content_types=['TITLE'],visible_literals=[dict(text='SYNTHETIC العربية 🙂',role='TITLE',confidence='HIGH',basis='PRINTED_PUBLICATION')],plate_or_plant_image_visible='NO',plant_label_visible='UNKNOWN',observations=['Synthetic full-frame observation.'],inferences=[],unknowns=['Synthetic unknown.'])
assert p.observation(o,1) and q.observation(o,1);assert p.inventory([o])==q.inventory([o]);cases.append('Unicode-schema-and-independent-literal-reference-inventory')
for key,value in [('PDF_page',True),('view_status','OK'),('plant_label_visible',True),('content_types',['invented'])]:
 bad={**o,key:value};assert not q.observation(bad,1)
 try:p.observation(bad,1)
 except ValueError:cases.append('observation-reject-'+key)
 else:raise AssertionError('schema')
readers=[]
for label in ['COMPLETE','PARTIAL','UNREADABLE','TRUNCATED','RESIZED','BAD_UTF8','BAD_SCALAR','WRONG_PAGE']:
 folder=OUT+'/record_'+label;io.local(folder).mkdir();path=folder+'/input.json';io.write(folder+'/01_view_intent.json',dict(utc=io.now(),PDF_page=1,frame_sha256=io.sha(first),pixels=pixels,full_frame_original_attempt=True,input_path=path))
 if label=='BAD_UTF8':io.local(path).write_bytes(b'\xff')
 elif label=='BAD_SCALAR':io.local(path).write_bytes(b'{"PDF_page":1,"bad":"\\ud800"}')
 else:
  v={**o,'view_status':label if label!='WRONG_PAGE' else 'COMPLETE','PDF_page':2 if label=='WRONG_PAGE' else 1};io.local(path).write_bytes(json.dumps(v,ensure_ascii=False).encode())
 s=io.owned([io.WORKER,'-X','utf8','tools/record_E909_observation.py',path,folder],folder+'/child',10);io.write(folder+'/terminal.json',s);valid=label in ['COMPLETE','PARTIAL','UNREADABLE','TRUNCATED','RESIZED'];assert s['child_ended'] and (s['returncode']==0)==valid
 if valid:assert io.local(folder+'/stop.json').exists()==(label!='COMPLETE')
 readers.append(label)
# Full eight-frame original intent/return sequence and corrupt literal rejection.
folder=OUT+'/sequence';io.local(folder).mkdir()
for row in work(rp,good)['pages']:
 n=row['PDF_page'];path=folder+'/input_'+str(n)+'.json';io.write(path,{**o,'PDF_page':n});io.write(folder+'/'+str(n).zfill(2)+'_view_intent.json',dict(utc=io.now(),PDF_page=n,frame_sha256=row['sha256'],pixels=row['pixels'],full_frame_original_attempt=True,input_path=path));s=io.owned([io.WORKER,'-X','utf8','tools/record_E909_observation.py',path,folder],folder+'/record_'+str(n),10);assert s['returncode']==0;io.write(folder+'/record_'+str(n)+'_terminal.json',s)
assert observations(rp,good,folder)['status']=='COMPLETE_WINDOW';cases.append('actual-eight-frame-recording-sequence')
path=folder+'/01_observation.json';v=io.read(path);io.local(path).rename(io.local(folder+'/original_01_observation.json'));v['observation']['visible_literals'][0]['text']='CORRUPTED';io.write(path,v)
try:observations(rp,good,folder)
except AssertionError:cases.append('corrupt-recorded-literal-rejected')
else:raise AssertionError('literal')
controls=[]
for label,code,timeout,cap in [('success','print(1)',5,100),('failure','raise SystemExit(7)',5,100),('timeout','import time;time.sleep(5)',.1,100),('output_cap','from pathlib import Path;Path("'+OUT+'/capfile/x").write_bytes(b"x"*101)',5,100)]:
 folder=OUT+'/capfile' if label=='output_cap' else OUT+'/control_'+label;io.local(folder).mkdir();s=render_owned([io.WORKER,'-X','utf8','-c',code],OUT+'/control_'+label+'_child',timeout,folder,cap);io.write(OUT+'/control_'+label+'_terminal.json',s);assert s['child_ended'] and s['timeout']==(label=='timeout') and s['output_cap_exceeded']==(label=='output_cap') and (s['returncode']==0)==(label in ['success','output_cap']);controls.append(label)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,actual_stage_cases=stages,actual_strictbyte_recorder_cases=readers,real_owned_renderer_controls=controls,actual_original_book_render_or_views=0,network_requests=0,external_visual_verification=False));print(json.dumps(dict(status='PASS',cases=len(cases),stages=len(stages))))
