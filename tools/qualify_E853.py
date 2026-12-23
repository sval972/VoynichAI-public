from pathlib import Path
import sys,json,copy,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E853_io as io,E853_contract as c,E853_reference as r
from tools.E853_pairs import analyze
from tools.E853_pairs_reference import verify
from tools.run_E853 import pipeline
from tools.E853_verify import work,observations
from tools.E841_render_process import run as render_owned
OUT=io.BASE+'/qualification';io.local(OUT).mkdir(parents=True);reg=io.read(io.REG);sr={**reg,'SYNTHETIC':True,'source_path':'results/E847/v1/qualification/v2/count_20.pdf','expected_PDF_page_count':20,'PDF_geometry_producer':'results/E851/v1/qualification/v2/actual_20/pypdf.json','PDF_geometry_reference':'results/E851/v1/qualification/v2/actual_20/all_pdfinfo_stdout.bin','bindings':{}};rp=OUT+'/registration.json';io.write(rp,sr);cases=[];stages=[]
assert c.plan(sr)==r.plan(sr) and [x['PDF_page'] for x in c.plan(sr)['pages']]==list(range(9,17));cases.append('fixed-range-and-independent-plan')
for label in ['good','renderer_failed','png_failed','missing_png_audit','corrupt_PNG','deadline']:
 out=OUT+'/stage_'+label
 def render(cmd,stem,timeout,folder,cap):
  if label=='renderer_failed':io.local(folder+'/page-09.png').mkdir()
  s=render_owned(cmd,stem,timeout,folder,cap)
  if label=='corrupt_PNG':
   path=folder+'/page-09.png';io.local(path).rename(io.local(out+'/original_page09.png'));io.local(path).write_bytes(b'corrupt PNG')
  return s
 def owner(cmd,stem,timeout):
  if label=='png_failed':io.write(out+'/pre_view_audit.json',dict(SYNTHETIC_collision=True))
  s=io.owned(cmd,stem,timeout)
  if label=='missing_png_audit' and s['returncode']==0:io.local(out+'/pre_view_audit.json').rename(io.local(out+'/preserved_pre_view.json'))
  return s
 ticks=iter([0,151,152]) if label=='deadline' else None;ready=pipeline(rp,out,owner=owner,render=render,clock=(lambda:next(ticks)) if ticks else time.monotonic);assert ready==work(rp,out)['ready']==(label=='good');stages.append(label)
good=OUT+'/stage_good';first=good+'/pages/page-09.png';frame=work(rp,good)['pages'][0];assert c.png(first,frame['pixels'])==r.png(first,frame['pixels']);cases.append('actual-PDF9-16-padding-and-PNG-independent-check')
def lit(text,role,confidence='HIGH',basis='PRINTED_PUBLICATION'):return dict(text=text,role=role,confidence=confidence,basis=basis)
def row(n,plate=False,literals=None):return dict(PDF_page=n,view_status='COMPLETE',printed_page_labels=[],content_types=['BOTANICAL_PLATE' if plate else 'PROSE'],visible_literals=literals or [],plate_or_plant_image_visible='YES' if plate else 'NO',plant_label_visible='NO' if plate else 'YES',observations=['SYNTHETIC العربية 🙂'],inferences=[],unknowns=[])
rows=[row(9,True,[lit('N.007','PLATE_IDENTIFIER')]),row(10,False,[lit('[7]','PLATE_IDENTIFIER'),lit('SYNTHETIC Diſplayed العربية 🙂','PLANT_LABEL')]),row(13,True,[lit('8','PLATE_IDENTIFIER')]),row(14,False,[lit('[8]','PLATE_IDENTIFIER'),lit('SYNTHETIC Name Two','PLANT_LABEL')])]
def ref(rows,n,i):return dict(PDF_page=n,literal_index=i,text=next(r for r in rows if r['PDF_page']==n)['visible_literals'][i]['text'])
def inventory(rows,pairs):
 result=[]
 for image,name,number in pairs:result.append(dict(illustration_PDF_page=image,name_literal=ref(rows,name,1),plate_id_on_image=ref(rows,image,0),plate_id_by_name=ref(rows,name,0),plate_number=number))
 linkedimages=[p['illustration_PDF_page'] for p in result];linkednames=[p['name_literal'] for p in result];images=[r['PDF_page'] for r in rows if r['view_status']=='COMPLETE' and r['plate_or_plant_image_visible']=='YES'];names=[ref(rows,r['PDF_page'],i) for r in rows if r['view_status']=='COMPLETE' for i,x in enumerate(r['visible_literals']) if x['role']=='PLANT_LABEL' and x['confidence']=='HIGH' and x['basis']=='PRINTED_PUBLICATION']
 return dict(pairs=result,unlinked_image_PDF_pages=[n for n in images if n not in linkedimages],unlinked_printed_name_references=[n for n in names if n not in linkednames],unknowns=[])
def same(label,rr,value,complete=True):
 result=analyze(rr,value,complete);assert verify(rr,value,complete,result);cases.append(label);return result
v=inventory(rows,[(9,10,7),(13,14,8)]);a=same('two-explicit-pairs-leadingzeros-Unicode-preserved',rows,v);assert a['P2']=='AT_LEAST_TWO_SOURCE_LINKED_CONTROL_CANDIDATES' and a['pair_count']==2 and a['prediction_image_without_readable_printed_name']
assert same('partial-window-no-admission',rows,v,False)['P2']=='NOT_READY_OR_PARTIAL'
assert same('single-pair-not-ready',rows[:2],inventory(rows[:2],[(9,10,7)]))['P2']=='NOT_READY_OR_PARTIAL'
for label,change in [('nonHIGH',lambda z:z[1]['visible_literals'][1].update(confidence='MEDIUM')),('handwrittenID',lambda z:z[0]['visible_literals'][0].update(basis='STAMP_OR_HANDWRITING')),('two-digit-runs',lambda z:z[0]['visible_literals'][0].update(text='7/8')),('nonASCII-digit',lambda z:z[0]['visible_literals'][0].update(text='٧')),('missing-ID',lambda z:z[0]['visible_literals'][0].update(role='OTHER'))]:
 rr=copy.deepcopy(rows);change(rr);result=same(label,rr,inventory(rr,[(13,14,8)]));assert result['pair_count']==1 and result['P2']=='NOT_READY_OR_PARTIAL'
for label,mutation in [('missing-pair',lambda x:x['pairs'].pop()),('changed-literal',lambda x:x['pairs'][0]['name_literal'].update(text='CORRUPT')),('wrong-number',lambda x:x['pairs'][0].update(plate_number=8)),('duplicate',lambda x:x['pairs'].append(copy.deepcopy(x['pairs'][0]))),('drop-unlinked',lambda x:x.update(unlinked_image_PDF_pages=[9]))]:
 vv=copy.deepcopy(v);mutation(vv);assert not verify(rows,vv,True,a)
 try:analyze(rows,vv,True)
 except ValueError:cases.append('refuse-'+label)
 else:raise AssertionError(label)
rr=copy.deepcopy(rows)+[row(15,True,[lit('9','PLATE_IDENTIFIER')])];assert same('unlinked-boundary-image-preserved-not-conflict',rr,inventory(rr,[(9,10,7),(13,14,8)]))['P2']=='AT_LEAST_TWO_SOURCE_LINKED_CONTROL_CANDIDATES'
rr=copy.deepcopy(rows);rr[1]['visible_literals'].append(lit('SECOND_AMBIGUOUS_NAME','PLANT_LABEL'));assert same('conflicting-duplicate-name-not-ready',rr,inventory(rr,[(13,14,8)]))['conflicting_plate_numbers']==[7]
readers=[];o=rows[0]
for label in ['COMPLETE','PARTIAL','UNREADABLE','TRUNCATED','RESIZED','BAD_UTF8','BAD_SCALAR','WRONG_PAGE']:
 folder=OUT+'/record_'+label;io.local(folder).mkdir();path=folder+'/input.json';io.write(folder+'/09_view_intent.json',dict(utc=io.now(),PDF_page=9,frame_sha256=frame['sha256'],pixels=frame['pixels'],full_frame_original_attempt=True,input_path=path))
 if label=='BAD_UTF8':io.local(path).write_bytes(b'\xff')
 elif label=='BAD_SCALAR':io.local(path).write_bytes(b'{"PDF_page":9,"bad":"\\ud800"}')
 else:io.local(path).write_bytes(json.dumps({**o,'view_status':label if label!='WRONG_PAGE' else 'COMPLETE','PDF_page':8 if label=='WRONG_PAGE' else 9},ensure_ascii=False).encode())
 s=io.owned([io.WORKER,'-X','utf8','tools/record_E853_observation.py',path,folder],folder+'/child',10);io.write(folder+'/terminal.json',s);valid=label in ['COMPLETE','PARTIAL','UNREADABLE','TRUNCATED','RESIZED'];assert s['child_ended'] and (s['returncode']==0)==valid
 if valid:assert io.local(folder+'/stop.json').exists()==(label!='COMPLETE')
 readers.append(label)
folder=OUT+'/sequence';io.local(folder).mkdir()
for f in work(rp,good)['pages']:
 n=f['PDF_page'];path=folder+'/input_'+str(n)+'.json';io.write(path,{**o,'PDF_page':n});io.write(folder+'/'+str(n).zfill(2)+'_view_intent.json',dict(utc=io.now(),PDF_page=n,frame_sha256=f['sha256'],pixels=f['pixels'],full_frame_original_attempt=True,input_path=path));s=io.owned([io.WORKER,'-X','utf8','tools/record_E853_observation.py',path,folder],folder+'/record_'+str(n),10);io.write(folder+'/record_'+str(n)+'_terminal.json',s);assert s['returncode']==0
assert observations(rp,good,folder)['status']=='COMPLETE_WINDOW';cases.append('actual-eight-frame-strictbyte-sequence')
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,actual_stage_cases=stages,actual_strictbyte_recorder_cases=readers,reused_immutable_E852_bounds_PNG_and_renderer_controls=True,actual_original_book_render_or_views=0,network_requests=0));print(json.dumps(dict(status='PASS',checks=len(cases))))
