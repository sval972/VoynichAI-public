from pathlib import Path
import sys,json,copy,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E846_io as io,E846_contract as p,E846_reference as q
from tools.E846_verify import work,decision
from tools.E846_view_contract import choose
from tools.E846_preflight import validate
from tools.run_E846 import pipeline
from tools.E841_render_process import run as render_owned
OUT=io.BASE+'/qualification';io.local(OUT).mkdir(parents=True,exist_ok=False);cases=[];reg=io.read('data/metadata/E846_preregistration.json')
x=io.owned([io.BUNDLED,'-X','utf8','tools/make_E846_fixtures.py',OUT],OUT+'/fixture_child',30);io.write(OUT+'/fixture_terminal.json',x);assert x['returncode']==0 and x['child_ended'];fixture=io.read(OUT+'/fixture_checks.json');assert fixture['status']=='PASS';cases+=fixture['cases']
source=OUT+'/count_37.pdf';sr={**reg,'source_path':source,'bindings':{},'SYNTHETIC':True};stages=[]
for mode in ['good','geometry_disagree','producer_failed','reference_failed','deadline','png_corrupt','missing_png_audit','malformed_geometry']:
 root=OUT+'/stage_'+mode;io.local(root).mkdir();rp=root+'/registration.json';io.write(rp,sr)
 def owner(command,stem,timeout):
  label=stem.rsplit('/',1)[-1]
  fail=(mode=='producer_failed' and label=='geometry') or (mode=='reference_failed' and label=='pdfinfo')
  if fail:
   x=io.owned([io.WORKER,'-X','utf8','-c','raise SystemExit(7)'],stem,timeout);l=io.read(stem+'_launch.json');io.local(stem+'_launch.json').rename(io.local(stem+'_original_launch.json'));l['command']=command;l['SYNTHETIC']=True;io.write(stem+'_launch.json',l);return {**x,'command':command}
  x=io.owned(command,stem,timeout)
  if label=='geometry' and mode in ['geometry_disagree','malformed_geometry']:
   path=root+'/work/producer_geometry.json';value=io.read(path);io.local(path).rename(io.local(root+'/preserved_original_geometry.json'))
   if mode=='geometry_disagree':value['pages'][0]['width']+=1
   else:value={}
   io.write(path,value)
  if label=='png' and mode=='missing_png_audit':io.local(root+'/work/pre_view_audit.json').rename(io.local(root+'/preserved_missing_png_audit.json'))
  return x
 def render(command,stem,timeout,folder,cap):
  x=render_owned(command,stem,timeout,folder,cap)
  if mode=='png_corrupt':
   path=folder+'/page-31.png';io.local(path).rename(io.local(root+'/preserved_original_page31.png'));io.local(path).write_bytes(b'corrupt synthetic PNG')
  return x
 ticks=iter([0,181,181]) if mode=='deadline' else None;ready=pipeline(rp,root+'/work',owner=owner,render=render,clock=(lambda:next(ticks)) if ticks else time.monotonic);checked=work(rp,root+'/work');assert ready==checked['ready']==(mode=='good');stages.append(dict(mode=mode,ready=ready,owned_stages=checked['owned_stages']))
goodroot=OUT+'/stage_good/work';info=io.read(goodroot+'/pdfinfo_supervisor.json')['stdout'];parsed=q.pdfinfo(info,[31,32]);assert parsed==io.read(goodroot+'/producer_geometry.json');cases.append('actual-Poppler-vs-pypdf-synthetic37-pages')
for name,broken in [('pagecount',info.replace('Pages:           37','Pages:           36')),('missing',''),('encrypted',info.replace('Encrypted:       no','Encrypted:       yes'))]:
 if broken==info:raise AssertionError('fixture mutation did not apply '+name)
 try:q.pdfinfo(broken,[31,32])
 except ValueError:cases.append('pdfinfo-reject-'+name)
 else:raise AssertionError(name)
row=dict(PDF_page=31,path=OUT+'/good.png',sha256=io.sha(OUT+'/good.png'),pixels=[20,30]);baseobs=dict(**row,view_status='COMPLETE',printed_page_labels=['synthetic'],observations=['UTF8 العربية 🙂'],inferences=[],unknowns=['synthetic'],visible_literals=[dict(text='p = 26 × (1/26)⁸; ا\u0301',role='GENERATION_RULE',basis='DISPLAYED_EQUATION',confidence='HIGH')],public_native_or_model_examples=[])
assert p.observation(baseobs,row,reg['record_keys']) and q.observation(baseobs,row,reg['record_keys']);cases.append('observation-Unicode-equation')
for label,key,value in [('badbasis','basis','OCR_GUESS'),('badrole','role','UNKNOWN_ROLE'),('badconfidence','confidence','CERTAIN')]:
 bad=copy.deepcopy(baseobs);bad['visible_literals'][0][key]=value;assert not p.observation(bad,row,reg['record_keys']) and not q.observation(bad,row,reg['record_keys']);cases.append('observation-reject-'+label)
readers=[]
for label in ['COMPLETE','PARTIAL','UNREADABLE','TRUNCATED','BAD_UTF8','BAD_SCALAR']:
 root=OUT+'/record_'+label;io.local(root).mkdir();io.write(root+'/31_view_intent.json',dict(utc=io.now(),**row,SYNTHETIC=True));path=root+'/input.json'
 if label=='BAD_UTF8':io.local(path).write_bytes(b'\xff')
 elif label=='BAD_SCALAR':io.local(path).write_bytes(b'{"PDF_page":31,"x":"\\ud800"}')
 else:
  value={k:v for k,v in baseobs.items() if k not in ['path','sha256','pixels']};value['view_status']=label
  with io.local(path).open('x',encoding='utf8') as f:json.dump(value,f,ensure_ascii=False)
 x=io.owned([io.WORKER,'-X','utf8','tools/record_E846_observation.py',path,root],root+'/child',10);io.write(root+'/terminal.json',x);assert x['child_ended'] and (x['returncode']==0)==(label not in ['BAD_UTF8','BAD_SCALAR'])
 if x['returncode']==0:
  o=io.read(root+'/31_observation.json');assert o['observations']==baseobs['observations'] and o['visible_literals']==baseobs['visible_literals'];assert io.local(root+'/stop.json').exists()==(label!='COMPLETE')
 readers.append(dict(label=label,returncode=x['returncode'],child_ended=True))
rows=[row,{**row,'PDF_page':32}];assert choose(rows,{},set(),False)==row and choose(rows,{31:baseobs},{31},False)['PDF_page']==32;cases.append('next-fixed-view-positive')
for obs,intents,stopped in [({}, {31},False),({31:{**baseobs,'view_status':'PARTIAL'}},{31},False),({},set(),True)]:
 try:choose(rows,obs,intents,stopped)
 except ValueError:cases.append('view-stop-or-pending-'+str(len(cases)))
 else:raise AssertionError('view')
nulls={k:None for k in reg['record_keys']};d=decision([],nulls,reg);assert d['P1']=='METHOD_RECORDS_PARTIAL_OR_UNKNOWN' and d['P2']=='PARTIAL';cases.append('empty-decision-not-wholepaperabsence')
o=copy.deepcopy(baseobs);o['visible_literals']=[dict(text='synthetic '+k,role=k,basis='DIRECT_PROSE',confidence='HIGH') for k in reg['record_keys']];o2={**o,'PDF_page':32};records={k:dict(PDF_page=31,literal_index=j,text='synthetic '+k,basis='DIRECT_PROSE',full_requirement_attested=True) for j,k in enumerate(reg['record_keys'])};assert decision([o,o2],records,reg)['all_required_inputs_resolved'];cases.append('full-synthetic-decision')
bad=copy.deepcopy(o);bad['visible_literals'][0]['confidence']='MEDIUM'
try:decision([bad,o2],records,reg)
except AssertionError:cases.append('MEDIUM-not-full-requirement')
else:raise AssertionError('confidence')
controls=[]
for label,code,timeout,cap in [('success','print(1)',5,4096),('failure','raise SystemExit(7)',5,4096),('timeout','import time;time.sleep(5)',0.1,4096),('output_cap','from pathlib import Path;Path(r"'+str(io.local(OUT+'/capfolder/payload.bin'))+'").write_bytes(bytes(4096))',5,100)]:
 folder=OUT+'/capfolder' if label=='output_cap' else OUT+'/process_'+label+'_folder';io.local(folder).mkdir();x=render_owned([io.WORKER,'-X','utf8','-c',code],OUT+'/process_'+label,timeout,folder,cap);io.write(OUT+'/process_'+label+'_terminal.json',x);assert x['child_ended'] and x['timeout']==(label=='timeout') and x['output_cap_exceeded']==(label=='output_cap');controls.append(dict(label=label,returncode=x['returncode'],timeout=x['timeout'],cap=x['output_cap_exceeded'],child_ended=True))
a=dict(script='tools/register_E846.py',worker_returncode=0,stop_reason=None,storage_events=[],started_utc='2000-01-01T00:00:00+00:00',finished_utc='2000-01-01T00:00:02+00:00');b={**a,'script':'tools/qualify_E846.py','started_utc':'2000-01-01T00:00:03+00:00','finished_utc':'2000-01-01T00:00:04+00:00'};r=dict(utc='2000-01-01T00:00:01+00:00');assert validate(r,a,b);cases.append('prospective-guard-positive')
for key,value in [('script','BAD'),('worker_returncode',True),('worker_returncode',1),('storage_events',[154]),('stop_reason','DISK'),('started_utc','2000-01-01T00:00:03+00:00'),('started_utc','2000-01-01T00:00:00')]:
 try:validate(r,{**a,key:value},b)
 except (AssertionError,TypeError,ValueError):cases.append('prospective-guard-reject-'+str(len(cases)))
 else:raise AssertionError('guard')
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,actual_stage_driver_cases=stages,actual_recorder_cases=readers,real_owned_render_process_cases=controls,negative_final_branches_qualified=True,no_real_source_geometry_render_or_views=True));print(json.dumps(dict(status='PASS',cases=len(cases),stages=len(stages),recorders=len(readers),controls=len(controls))))
