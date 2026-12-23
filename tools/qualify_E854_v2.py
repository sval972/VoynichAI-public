from pathlib import Path
import sys,json,copy,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E854_io as io,E854_contract as c,E854_reference as q
from tools.E854_pairs import analyze
from tools.E854_pairs_reference import verify
from tools.run_E854 import pipeline
from tools.E854_verify import work,observations
from tools.E841_render_process import run as render_owned
OUT=io.BASE+'/qualification/v2';io.local(OUT).mkdir(parents=True);cases=[];stages=[];fixture='results/E846/v1/qualification/count_37.pdf'
for name,cmd in [('producer',[io.BUNDLED,'-X','utf8','tools/E851_metadata_worker.py','pypdf',fixture,OUT+'/fixture_producer.json']),('reference',[str(Path(io.RENDERER).with_name('pdfinfo.exe')),'-enc','UTF-8','-f','1','-l','37','-box',str(io.local(fixture))])]:
 s=io.owned(cmd,OUT+'/fixture_'+name,30);io.write(OUT+'/fixture_'+name+'_terminal.json',s);assert s['returncode']==0 and s['child_ended'] and not s['timeout']
sr={**io.read(io.REG),'SYNTHETIC':True,'source_path':fixture,'expected_PDF_page_count':37,'PDF_geometry_producer':OUT+'/fixture_producer.json','PDF_geometry_reference':OUT+'/fixture_reference_stdout.bin','bindings':{}};rp=OUT+'/registration.json';io.write(rp,sr);assert c.plan(sr)==q.plan(sr) and [x['PDF_page'] for x in c.plan(sr)['pages']]==list(range(17,33));cases.append('fresh37pagefixture-and-independent16frame-plan')
for label in ['good','renderer_failed','png_failed','missing_png_audit','corrupt_PNG','deadline']:
 out=OUT+'/stage_'+label
 def render(cmd,stem,timeout,folder,cap):
  if label=='renderer_failed':io.local(folder+'/page-17.png').mkdir()
  s=render_owned(cmd,stem,timeout,folder,cap)
  if label=='corrupt_PNG':
   path=folder+'/page-17.png';io.local(path).rename(io.local(out+'/original_page17.png'));io.local(path).write_bytes(b'corrupt PNG')
  return s
 def owner(cmd,stem,timeout):
  if label=='png_failed':io.write(out+'/pre_view_audit.json',dict(SYNTHETIC_collision=True))
  s=io.owned(cmd,stem,timeout)
  if label=='missing_png_audit' and s['returncode']==0:io.local(out+'/pre_view_audit.json').rename(io.local(out+'/preserved_pre_view.json'))
  return s
 ticks=iter([0,151,152]) if label=='deadline' else None;ready=pipeline(rp,out,owner=owner,render=render,clock=(lambda:next(ticks)) if ticks else time.monotonic);assert ready==work(rp,out)['ready']==(label=='good');stages.append(label)
# Actual source-free plans distinguish the old40MiB budget from the new64MiB cap.
template=io.read(OUT+'/fixture_producer.json')
for w,h,expect in [(300,1000,True),(400,1000,False)]:
 v=copy.deepcopy(template);text='Pages: 37\nEncrypted: no\n'
 for r in v['value']['pages']:
  n=r['PDF_page'];r['MediaBox']=r['CropBox']=[0,0,w,h];text+=f'Page {n} rot: 0\nPage {n} MediaBox: 0 0 {w} {h}\nPage {n} CropBox: 0 0 {w} {h}\n'
 pp=OUT+'/cap_'+str(w)+'.json';rr=OUT+'/cap_'+str(w)+'.txt';io.write(pp,v);io.local(rr).write_bytes(text.encode());reg={**sr,'PDF_geometry_producer':pp,'PDF_geometry_reference':rr}
 for f in [c.plan,q.plan]:
  try:a=f(reg)
  except ValueError:assert not expect
  else:assert expect and a['aggregate_RGB_bytes']==16*w*2*h*2*3
 cases.append('newRGB64MiB-boundary-'+str(w))
good=OUT+'/stage_good';frame=work(rp,good)['pages'][0];assert c.png(frame['path'],frame['pixels'])==q.png(frame['path'],frame['pixels']);cases.append('actual17-32filepadding-and-CRC-rowlength')
def lit(text,role):return dict(text=text,role=role,confidence='HIGH',basis='PRINTED_PUBLICATION')
def row(n,image,literals):return dict(PDF_page=n,view_status='COMPLETE',printed_page_labels=[],content_types=['BOTANICAL_PLATE' if image else 'PROSE'],visible_literals=literals,plate_or_plant_image_visible='YES' if image else 'NO',plant_label_visible='NO' if image else 'YES',observations=['SYNTHETIC العربية 🙂'],inferences=[],unknowns=[])
rows=[row(15,True,[lit('362','PLATE_IDENTIFIER')]),row(18,False,[lit('[362]','PLATE_IDENTIFIER'),lit('SYNTHETIC Inherited Name','PLANT_LABEL')]),row(21,True,[lit('363','PLATE_IDENTIFIER')]),row(24,False,[lit('[363]','PLATE_IDENTIFIER'),lit('SYNTHETIC NewNameOne','PLANT_LABEL')]),row(27,True,[lit('364','PLATE_IDENTIFIER')]),row(30,False,[lit('[364]','PLATE_IDENTIFIER'),lit('SYNTHETIC NewNameTwo Diſplayed','PLANT_LABEL')])]
def inventory(rr,triples):
 ref=lambda n,i:dict(PDF_page=n,literal_index=i,text=next(r for r in rr if r['PDF_page']==n)['visible_literals'][i]['text']);pairs=[dict(illustration_PDF_page=i,name_literal=ref(n,1),plate_id_on_image=ref(i,0),plate_id_by_name=ref(n,0),plate_number=k) for i,n,k in triples];usedimages=[p['illustration_PDF_page'] for p in pairs];usednames=[p['name_literal'] for p in pairs];names=[ref(r['PDF_page'],j) for r in rr for j,x in enumerate(r['visible_literals']) if x['role']=='PLANT_LABEL'];return dict(pairs=pairs,unlinked_image_PDF_pages=[r['PDF_page'] for r in rr if r['plate_or_plant_image_visible']=='YES' and r['PDF_page']not in usedimages],unlinked_printed_name_references=[x for x in names if x not in usednames],unknowns=[])
v=inventory(rows,[(15,18,362),(21,24,363),(27,30,364)]);a=analyze(rows,v,True);assert verify(rows,v,True,a) and a['primary_pair_count']==2 and a['inherited_pair_count']==1 and a['P2']=='AT_LEAST_TWO_NEW_WINDOW_SOURCE_LINKED_CANDIDATES';cases.append('two-new-plus-one-inherited-separated')
rr=rows[:4];vv=inventory(rr,[(15,18,362),(21,24,363)]);a=analyze(rr,vv,True);assert verify(rr,vv,True,a) and a['P2']=='NOT_READY_OR_PARTIAL';cases.append('one-new-plus-inherited-cannot-pass')
a=analyze(rows,v,False);assert verify(rows,v,False,a) and a['P2']=='NOT_READY_OR_PARTIAL';cases.append('partial16frame-window-no-admission')
bad=copy.deepcopy(a);bad['primary_pair_count']=3;assert not verify(rows,v,False,bad);cases.append('corrupted-primary-count-rejected')
readers=[];o=rows[2]
for label in ['COMPLETE','PARTIAL','UNREADABLE','TRUNCATED','RESIZED','BAD_UTF8','BAD_SCALAR','WRONG_PAGE']:
 folder=OUT+'/record_'+label;io.local(folder).mkdir();path=folder+'/input.json';io.write(folder+'/17_view_intent.json',dict(utc=io.now(),PDF_page=17,frame_sha256=frame['sha256'],pixels=frame['pixels'],full_frame_original_attempt=True,input_path=path))
 if label=='BAD_UTF8':io.local(path).write_bytes(b'\xff')
 elif label=='BAD_SCALAR':io.local(path).write_bytes(b'{"PDF_page":17,"bad":"\\ud800"}')
 else:io.local(path).write_bytes(json.dumps({**o,'PDF_page':16 if label=='WRONG_PAGE' else 17,'view_status':label if label!='WRONG_PAGE' else 'COMPLETE'},ensure_ascii=False).encode())
 s=io.owned([io.WORKER,'-X','utf8','tools/record_E854_observation.py',path,folder],folder+'/child',10);io.write(folder+'/terminal.json',s);valid=label in ['COMPLETE','PARTIAL','UNREADABLE','TRUNCATED','RESIZED'];assert s['child_ended'] and (s['returncode']==0)==valid
 if valid:assert io.local(folder+'/stop.json').exists()==(label!='COMPLETE')
 readers.append(label)
folder=OUT+'/sequence';io.local(folder).mkdir()
for f in work(rp,good)['pages']:
 n=f['PDF_page'];path=folder+'/input_'+str(n)+'.json';io.write(path,{**o,'PDF_page':n});io.write(folder+'/'+str(n).zfill(2)+'_view_intent.json',dict(utc=io.now(),PDF_page=n,frame_sha256=f['sha256'],pixels=f['pixels'],full_frame_original_attempt=True,input_path=path));s=io.owned([io.WORKER,'-X','utf8','tools/record_E854_observation.py',path,folder],folder+'/record_'+str(n),10);io.write(folder+'/record_'+str(n)+'_terminal.json',s);assert s['returncode']==0
assert observations(rp,good,folder)['status']=='COMPLETE_WINDOW';cases.append('actual16frame-sequence-completeness')
# Tiny real process checks the prospectively increased compressed cap field without creating large files.
capfolder=OUT+'/cap_control';io.local(capfolder).mkdir();s=render_owned([io.WORKER,'-X','utf8','-c','print(1)'],OUT+'/cap_control_child',5,capfolder,32*1024**2);io.write(OUT+'/cap_control_terminal.json',s);assert s['returncode']==0 and io.read(OUT+'/cap_control_child_launch.json')['compressed_output_cap']==33554432;cases.append('new32MiB-renderer-cap-bound')
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,actual_stage_cases=stages,actual_strictbyte_recorder_cases=readers,actual16frame_sequence=True,reused_immutable_E852_bounds_PNG_controls_and_E853_pair_tests_not_fresh=True,actual_original_book_render_or_views=0,network_requests=0));print(json.dumps(dict(status='PASS',checks=len(cases))))
