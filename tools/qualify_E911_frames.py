from pathlib import Path
import sys,json,time,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E911_io as io,E911_contract as A,E911_reference as B
from tools.run_E911 import pipeline
from tools.E911_verify import work,observations
from tools.E911_gate import prepare,check
from tools.E841_render_process import run as render_owned
Q=io.BASE+'/qualification';io.local(Q).mkdir(parents=True,exist_ok=True);cases=[]
assert io.local('results/E910/v1/qualification/owned32.pdf').exists()
s=io.owned([io.BUNDLED,'-B','-X','utf8','tools/E911_make_fixture.py'],Q+'/make_fixture',15);io.write(Q+'/make_fixture_terminal.json',s)
assert s['returncode']==0 and s['child_ended']and not s['timeout']
cmd=[str(Path(io.RENDERER).with_name('pdfinfo.exe')),'-enc','UTF-8','-f','1','-l','32','-box',str(io.local('results/E910/v1/qualification/owned32.pdf'))]
s=io.owned(cmd,Q+'/pdfinfo_native',15);io.write(Q+'/pdfinfo_native_terminal.json',s);assert s['returncode']==0 and s['child_ended']and not s['timeout']
reg=io.read(io.REG);sr={**reg,'SYNTHETIC':True,'source_path':'results/E910/v1/qualification/owned32.pdf','expected_PDF_page_count':32,
 'PDF_geometry_producer':Q+'/pypdf.json','PDF_geometry_reference':Q+'/pdfinfo_native_stdout.bin','bindings':{}}
rp=Q+'/registration.json';io.write(rp,sr)
assert A.plan(sr)==B.plan(sr)and len(A.plan(sr)['pages'])==8;cases.append('actual32page_independent_selected8_pixelplan')
for key,val in [('DPI',True),('DPI',216),('fixed_PDF_pages',list(range(1,9))),('expected_PDF_page_count',31)]:
 for fn in [A.plan,B.plan]:
  try:fn({**sr,key:val})
  except (ValueError,IndexError):pass
  else:raise AssertionError(key)
 cases.append('bad_plan_'+key)
stages=[]
for label in ['good','renderer_failed','png_failed','missing_png_audit','corrupt_PNG','deadline']:
 out=Q+'/stage_'+label
 def render(cmd,stem,timeout,folder,cap):
  if label=='renderer_failed':io.local(folder+'/page-25.png').mkdir()
  s=render_owned(cmd,stem,timeout,folder,cap)
  if label=='corrupt_PNG':
   path=folder+'/page-25.png';io.local(path).rename(io.local(out+'/original_page25.png'));io.local(path).write_bytes(b'owned corrupt PNG')
  return s
 def owner(cmd,stem,timeout):
  if label=='png_failed':io.write(out+'/pre_view_audit.json',dict(SYNTHETIC_output_collision=True))
  s=io.owned(cmd,stem,timeout)
  if label=='missing_png_audit'and s['returncode']==0:io.local(out+'/pre_view_audit.json').rename(io.local(out+'/preserved_pre_view.json'))
  return s
 ticks=iter([0,151,152])if label=='deadline'else None
 ready=pipeline(rp,out,owner=owner,render=render,clock=(lambda:next(ticks))if ticks else time.monotonic)
 assert work(rp,out)['ready']==ready==(label=='good');stages.append(label)
good=Q+'/stage_good';first=good+'/pages/page-25.png';pixels=work(rp,good)['pages'][0]['pixels']
assert A.png(first,pixels)==B.png(first,pixels);cases.append('actual_RGB_Pillow_and_independent_PNG_checks')
raw=io.local(first).read_bytes()
for name,bad in [('signature',b'X'+raw[1:]),('CRC',raw[:29]+bytes([raw[29]^1])+raw[30:]),('truncated',raw[:-1]),('trailing',raw+b'X')]:
 path=Q+'/bad_'+name+'.png';io.local(path).write_bytes(bad)
 try:B.png(path,pixels)
 except ValueError:pass
 else:raise AssertionError(name)
 cases.append('PNG_refusal_'+name)
snapshot=good+'/independent_pre_view_audit.json';assert prepare(rp,good,snapshot,synthetic=True)
assert len(check(snapshot,synthetic=True)['pages'])==8;cases.append('complete_independent_bound_gate_actual_entry')
changed=copy.deepcopy(io.read(snapshot));changed['bindings'][first]='0'*64;bad=Q+'/bad_snapshot_hash.json';io.write(bad,changed)
try:check(bad,synthetic=True)
except AssertionError:pass
else:raise AssertionError('gate_binding_corruption')
cases.append('gate_binding_corruption_refused')
changed=copy.deepcopy(io.read(snapshot));corrupt=Q+'/changed_frame.png';io.local(corrupt).write_bytes(raw+b'ownedextra')
old_hash=changed['bindings'].pop(first);changed['bindings'][corrupt]=old_hash;changed['pages'][0]['path']=corrupt
bad=Q+'/bad_snapshot_frame.json';io.write(bad,changed)
try:check(bad,synthetic=True)
except AssertionError:pass
else:raise AssertionError('gate_frame_corruption')
cases.append('gate_actual_changed_frame_refused')
o=dict(PDF_page=25,view_status='COMPLETE',printed_page_labels=[],content_types=['BLANK'],visible_literals=[],
 plate_or_plant_image_visible='NO',plant_label_visible='NO',observations=['Owned synthetic frame only.'],inferences=[],unknowns=[],
 botanical_specimen_visible='NO',incidental_graphic_visible='NO',pair_claims=[],documented_locators=[],plate_number_claims=[])
assert A.observation(o,25)and B.observation(o,25)
recorders=[]
for label in ['COMPLETE','PARTIAL','UNREADABLE','TRUNCATED','RESIZED','BAD_UTF8','BAD_EXTENSION','WRONG_PAGE']:
 folder=Q+'/record_'+label;io.local(folder).mkdir();path=folder+'/input.json'
 io.write(folder+'/25_view_intent.json',dict(utc=io.now(),PDF_page=25,frame_sha256=io.sha(first),pixels=pixels,full_frame_original_attempt=True,input_path=path,pre_view_snapshot_sha256=io.sha(snapshot)))
 if label=='BAD_UTF8':io.local(path).write_bytes(b'\xff')
 else:
  v=copy.deepcopy(o);v['view_status']=label if label not in ['BAD_EXTENSION','WRONG_PAGE']else'COMPLETE'
  if label=='BAD_EXTENSION':v.pop('botanical_specimen_visible')
  if label=='WRONG_PAGE':v['PDF_page']=26
  io.local(path).write_bytes(json.dumps(v).encode('utf8'))
 s=io.owned([io.WORKER,'-B','-X','utf8','tools/record_E911_observation.py',path,folder],folder+'/child',10);io.write(folder+'/terminal.json',s)
 valid=label in ['COMPLETE','PARTIAL','UNREADABLE','TRUNCATED','RESIZED']
 assert s['child_ended']and(s['returncode']==0)==valid
 if valid:assert io.local(folder+'/stop.json').exists()==(label!='COMPLETE')
 recorders.append(label)
folder=Q+'/sequence';io.local(folder).mkdir()
for row in check(snapshot,synthetic=True)['pages']:
 n=row['PDF_page'];path=folder+'/input_'+str(n)+'.json';io.write(path,{**o,'PDF_page':n})
 io.write(folder+'/'+str(n).zfill(2)+'_view_intent.json',dict(utc=io.now(),PDF_page=n,frame_sha256=row['sha256'],pixels=row['pixels'],full_frame_original_attempt=True,input_path=path,pre_view_snapshot_sha256=io.sha(snapshot)))
 s=io.owned([io.WORKER,'-B','-X','utf8','tools/record_E911_observation.py',path,folder],folder+'/record_'+str(n),10)
 io.write(folder+'/record_'+str(n)+'_terminal.json',s);assert s['returncode']==0 and s['child_ended']and not s['timeout']
v=observations(rp,good,folder);assert v['status']=='COMPLETE_WINDOW'and A.inventory(v['observations'])==B.inventory(v['observations'])
assert A.inventory(v['observations'])['primary_prediction_pass']is False;cases.append('complete8frame_sequence_and_negative_inventory')
path=folder+'/25_observation.json';v=io.read(path);io.local(path).rename(io.local(folder+'/original_09_observation.json'));v['observation']['botanical_specimen_visible']='YES';io.write(path,v)
try:observations(rp,good,folder)
except AssertionError:pass
else:raise AssertionError('changed_observation')
cases.append('corrupted_recorded_observation_refused')
controls=[]
for name,code,timeout,cap in [('success','print(1)',5,100),('failure','raise SystemExit(7)',5,100),('timeout','import time;time.sleep(5)',.1,100),('output_cap','from pathlib import Path;Path("'+Q+'/capfile/x").write_bytes(b"x"*101)',5,100)]:
 folder=Q+'/capfile'if name=='output_cap'else Q+'/control_'+name;io.local(folder).mkdir()
 s=render_owned([io.WORKER,'-B','-X','utf8','-c',code],Q+'/control_'+name+'_child',timeout,folder,cap);io.write(Q+'/control_'+name+'_terminal.json',s)
 assert s['child_ended']and s['timeout']==(name=='timeout')and s['output_cap_exceeded']==(name=='output_cap')and(s['returncode']==0)==(name in ['success','output_cap'])
 controls.append(name)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,cases=cases,
 actual_fixture_page_count=32,actual_rendered_fixture_frames=8,actual_stage_cases=stages,
 actual_recorder_cases=recorders,owned_renderer_controls=controls,independent_gate_and_corruption_cases=True,
 actual_book_source_render_or_views=0,network_requests=0,external_visual_verification=False))
print('E911 actual32page fixture/render/gate/recorders and driver controls PASS; no book source.')
