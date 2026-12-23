from pathlib import Path
import sys,json,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E856_io as io,E856_contract as p,E856_reference as q,E856_reader as reader
from tools.run_E856 import pipeline
from tools.E856_verify import check
OUT=io.BASE+'/qualification';io.local(OUT).mkdir(parents=True);cases=[];stages=[]
bundle=dict(observations={},pairs=[],frame_audits={'E853':[],'E854':[]},registered_source_hashes={},prior_E853_P2='NOT_READY_OR_PARTIAL',E854_P2='AT_LEAST_TWO_NEW_WINDOW_SOURCE_LINKED_CANDIDATES')
for plate,image,name,text in p.EXPECTED:
 def lit(t,role):return dict(text=t,role=role,confidence='HIGH',basis='PRINTED_PUBLICATION')
 bundle['observations'][str(image)]=dict(view_status='COMPLETE',visible_literals=[lit(str(plate),'PLATE_IDENTIFIER')],plate_or_plant_image_visible='YES',plant_label_visible='NO')
 bundle['observations'][str(name)]=dict(view_status='COMPLETE',visible_literals=[lit('[ '+str(plate)+' ]','PLATE_IDENTIFIER'),lit(text,'PLANT_LABEL')],plate_or_plant_image_visible='NO',plant_label_visible='YES')
 ref=lambda n,i:dict(PDF_page=n,literal_index=i,text=bundle['observations'][str(n)]['visible_literals'][i]['text'])
 bundle['pairs'].append(dict(plate_number=plate,illustration_PDF_page=image,name_literal=ref(name,1),plate_id_on_image=ref(image,0),plate_id_by_name=ref(name,0)))
 scope='E853' if image in [9,15] else 'E854';path=f'results/{scope}/v1/work/pages/page-{image:03}.png';h=(str(plate)*22)[:64];bundle['registered_source_hashes'][path]=h;bundle['frame_audits'][scope].append(dict(PDF_page=image,path=path,pixels=[732,1254],mode='RGB',full_frame=True,sha256=h))
a=p.compile(bundle);assert a==q.compile(bundle) and p.canonical_hash(a)==q.canonical_hash(a) and len(a['items'])==4 and a['prospective_input_count']==13 and len(a['remaining_readiness'])==6;cases.append('independent-complete-design-and-canonicalhash')
for label,mutate in [('heading',lambda b:b['pairs'][0]['name_literal'].update(text='MODERN_ALIAS')),('hash',lambda b:b['frame_audits']['E853'][0].update(sha256='0'*64)),('order',lambda b:b['pairs'].reverse()),('duplicate',lambda b:b['pairs'].append(copy.deepcopy(b['pairs'][0]))),('role',lambda b:b['observations']['12']['visible_literals'][1].update(role='OTHER')),('confidence',lambda b:b['observations']['12']['visible_literals'][1].update(confidence='MEDIUM')),('handwriting',lambda b:b['observations']['9']['visible_literals'][0].update(basis='STAMP_OR_HANDWRITING')),('wrongID',lambda b:b['observations']['9']['visible_literals'][0].update(text='999')),('partialview',lambda b:b['observations']['9'].update(view_status='PARTIAL')),('pixels',lambda b:b['frame_audits']['E853'][0].update(pixels=[731,1254])),('mode',lambda b:b['frame_audits']['E853'][0].update(mode='RGBA')),('priorgate',lambda b:b.update(prior_E853_P2='REPAIRED_SUCCESS'))]:
 b=copy.deepcopy(bundle);mutate(b)
 for f in [p.compile,q.compile]:
  try:f(b)
  except (ValueError,KeyError,TypeError,IndexError):pass
  else:raise AssertionError(label)
 cases.append('refuse-'+label)
assert reader.text(dict(P0='PASS',P1='COMPLETE',P2='DESIGN',P3='NONE',canonical_design_sha256=p.canonical_hash(a),design=a)).isascii();cases.append('boundedASCII-design-summary')
src=OUT+'/synthetic_bundle.json';io.write(src,bundle)
for label in ['good','failed_worker','missing_result','timeout','deadline']:
 out=OUT+'/stage_'+label
 def owner(cmd,stem,timeout):
  if label=='failed_worker':io.write(cmd[-1],dict(SYNTHETIC_exclusive_output_collision=True))
  s=io.owned(cmd,stem,.000001 if label=='timeout' else timeout)
  if label=='missing_result' and s['returncode']==0:io.local(cmd[-1]).rename(io.local(cmd[-1]+'.preserved'))
  return s
 ticks=iter([0,121,122]) if label=='deadline' else None;ready=pipeline(out,src,owner=owner,clock=(lambda:next(ticks)) if ticks else __import__('time').monotonic);result=check(out,src);assert ready==(result['P0']=='PASS_SCOPED_PROVENANCE')==(label=='good');stages.append(label)
good=OUT+'/stage_good';path=good+'/reference.json';v=io.read(path);io.local(path).rename(io.local(good+'/original_reference.json'));v['value']['prospective_input_count']=12;io.write(path,v)
try:check(good,src)
except AssertionError:cases.append('actual-counter-corruption-rejected')
else:raise AssertionError('counter')
controls=[]
for label,code,timeout in [('success','print(1)',5),('failure','raise SystemExit(7)',5),('timeout','import time;time.sleep(5)',.1)]:
 s=io.owned([io.WORKER,'-X','utf8','-c',code],OUT+'/process_'+label,timeout);io.write(OUT+'/process_'+label+'_terminal.json',s);assert s['child_ended'] and s['timeout']==(label=='timeout') and (s['returncode']==0)==(label=='success');controls.append(label)
readers=[]
for label in ['COMPLETE','PARTIAL','TRUNCATED','BAD_UTF8','BAD_SCALAR']:
 base=OUT+'/nested/reading_'+label;io.local(base).mkdir(parents=True);io.write(base+'/intent.json',dict(utc=io.now(),SYNTHETIC=True));path=base+'/input.json'
 if label=='BAD_UTF8':io.local(path).write_bytes(b'\xff')
 elif label=='BAD_SCALAR':io.local(path).write_bytes(b'{"status":"COMPLETE","note":"\\ud800"}')
 else:io.local(path).write_bytes(json.dumps(dict(status=label,note='SYNTHETIC العربية 🙂 strict bytes.'),ensure_ascii=False).encode())
 s=io.owned([io.WORKER,'-X','utf8','tools/record_E856_reading.py',base,path],base+'/child',10);io.write(base+'/terminal.json',s);assert s['child_ended'] and (s['returncode']==0)==(label not in ['BAD_UTF8','BAD_SCALAR']);readers.append(label)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,actual_stage_cases=stages,real_owned_process_controls=controls,actual_strictbyte_readers=readers,actual_control_design_compilation_from_registered_source_inputs=False,pixel_decode_views_network_weights_install_model_native=0));print(json.dumps(dict(status='PASS',checks=len(cases))))
