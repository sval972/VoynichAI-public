from pathlib import Path
import sys,json,copy,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E847_io as io,E847_contract as p,E847_reference_v2 as q
from tools.E847_verify_v2 import work
from tools.E847_inventory import analyze
from tools.E847_inventory_reference import verify
from tools.E847_preflight_v2 import validate
from tools.E846_view_contract import choose
from tools.run_E847_v2 import pipeline
from tools.E841_render_process import run as render_owned
OUT=io.BASE+'/qualification/v2';io.local(OUT).mkdir(parents=True,exist_ok=False);cases=[];reg=io.read('data/metadata/E847_preregistration.json');pages=reg['fixed_PDF_pages']
x=io.owned([io.BUNDLED,'-X','utf8','tools/make_E847_fixtures.py',OUT],OUT+'/fixture_child',30);io.write(OUT+'/fixture_terminal.json',x);assert x['returncode']==0 and x['child_ended'];f=io.read(OUT+'/fixture_checks.json');assert f['status']=='PASS';cases+=f['cases']
sr={**reg,'source_path':OUT+'/count_21.pdf','bindings':{},'SYNTHETIC':True};stages=[]
for mode in ['good','geometry_disagree','producer_failed','reference_failed','deadline','png_corrupt','missing_png_audit','malformed_geometry']:
 root=OUT+'/stage_'+mode;io.local(root).mkdir();rp=root+'/registration.json';io.write(rp,sr)
 def owner(command,stem,timeout):
  name=stem.rsplit('/',1)[-1]
  if (mode=='producer_failed' and name=='geometry') or (mode=='reference_failed' and name=='pdfinfo'):
   z=io.owned([io.WORKER,'-X','utf8','-c','raise SystemExit(7)'],stem,timeout);v=io.read(stem+'_launch.json');io.local(stem+'_launch.json').rename(io.local(stem+'_original_launch.json'));v['command']=command;v['SYNTHETIC']=True;io.write(stem+'_launch.json',v);return {**z,'command':command}
  z=io.owned(command,stem,timeout)
  if name=='geometry' and mode in ['geometry_disagree','malformed_geometry']:
   path=root+'/work/producer_geometry.json';v=io.read(path);io.local(path).rename(io.local(root+'/original_geometry.json'))
   if mode=='geometry_disagree':v['pages'][0]['width']+=1
   else:v={}
   io.write(path,v)
  if name=='png' and mode=='missing_png_audit':io.local(root+'/work/pre_view_audit.json').rename(io.local(root+'/preserved_missing_pre_view.json'))
  return z
 def render(command,stem,timeout,folder,cap):
  z=render_owned(command,stem,timeout,folder,cap)
  if mode=='png_corrupt':io.local(folder+'/page-09.png').rename(io.local(root+'/original_page09.png'));io.local(folder+'/page-09.png').write_bytes(b'synthetic corrupt PNG')
  return z
 ticks=iter([0,241,241]) if mode=='deadline' else None;ready=pipeline(rp,root+'/work',owner=owner,render=render,clock=(lambda:next(ticks)) if ticks else time.monotonic);v=work(rp,root+'/work');assert ready==v['ready']==(mode=='good');stages.append(dict(mode=mode,ready=ready,owned_stages=v['owned_stages']))
good=OUT+'/stage_good/work';assert io.local(good+'/pages/page-09.png').exists() and len(list(io.local(good+'/pages').glob('*.png')))==6;cases.append('page09-zero-padding-and-six-frame-inventory')
info=io.read(good+'/pdfinfo_supervisor.json')['stdout'];a=io.read(good+'/producer_geometry.json');b=q.pdfinfo(info,pages);assert q.agrees(a,b);cases.append('actual-independent-synthetic-geometry')
for name,bad in [('count',info.replace('Pages:           21','Pages:           20')),('missing',''),('encrypted',info.replace('Encrypted:       no','Encrypted:       yes'))]:
 assert bad!=info
 try:q.pdfinfo(bad,pages)
 except ValueError:cases.append('pdfinfo-reject-'+name)
 else:raise AssertionError(name)
base=copy.deepcopy(a);base['pages'][0]['width']=100.1001;base['pages'][0]['pixels']=[201,280]
for width,pixels,rotation,unit,want in [(100.1005,[201,280],0,1,True),(100.1011,[201,280],0,1,True),(100.1012,[201,280],0,1,False),(100.1005,[200,280],0,1,False),(100.1005,[201,280],360,1,True),(100.1005,[201,280],0,2,False)]:
 other=copy.deepcopy(base);other['pages'][0].update(width=width,pixels=pixels,rotation=rotation,unit=unit);assert q.agrees(base,other)==want;cases.append('geometry-precision-and-pixel-guard-'+str(len(cases)))
row=dict(PDF_page=9,path=OUT+'/good.png',sha256=io.sha(OUT+'/good.png'),pixels=[20,30]);o=dict(**row,view_status='COMPLETE',printed_page_labels=['synthetic'],observations=['UTF8 العربية 🙂'],inferences=[],unknowns=['synthetic'],visible_literals=[dict(text='Synthetic source FOO line2',role='PANEL_SOURCE_LABEL',basis='VISIBLE_PANEL_LABEL',confidence='HIGH'),dict(text='SYNTHETIC_TYPE ا\u0301',role='ANNOTATION_LABEL',basis='FIGURE_CAPTION',confidence='HIGH')],public_native_or_model_examples=[],figure_regions=[dict(local_id='P09-G01',printed_figure_number=1,continuation=False,printed_panel_labels=['a','b'],uncertain_graphical_grouping=False)])
assert p.observation(o,row) and q.observation(o,row);cases.append('Unicode-observation-and-source-region-schema')
for key,value in [('local_id','P08-G01'),('printed_figure_number',True),('continuation',1),('printed_panel_labels',['a','a'])]:
 bad=copy.deepcopy(o);bad['figure_regions'][0][key]=value;assert not p.observation(bad,row) and not q.observation(bad,row);cases.append('region-schema-reject-'+key)
readers=[]
for label in ['COMPLETE','PARTIAL','UNREADABLE','TRUNCATED','BAD_UTF8','BAD_SCALAR','OUTSIDE_PAGE']:
 root=io.BASE+'/qualification/record_v2_'+label;io.local(root).mkdir();io.write(root+'/09_view_intent.json',dict(utc=io.now(),**row,SYNTHETIC=True));path=root+'/input.json'
 if label=='BAD_UTF8':io.local(path).write_bytes(b'\xff')
 elif label=='BAD_SCALAR':io.local(path).write_bytes(b'{"PDF_page":9,"x":"\\ud800"}')
 else:
  value={k:v for k,v in o.items() if k not in ['path','sha256','pixels']};value['view_status']=label if label!='OUTSIDE_PAGE' else 'COMPLETE'
  if label=='OUTSIDE_PAGE':value['PDF_page']=8
  with io.local(path).open('x',encoding='utf8') as fp:json.dump(value,fp,ensure_ascii=False)
 z=io.owned([io.WORKER,'-X','utf8','tools/record_E847_observation.py',path,root],root+'/child',10);io.write(root+'/terminal.json',z);assert z['child_ended'] and (z['returncode']==0)==(label in ['COMPLETE','PARTIAL','UNREADABLE','TRUNCATED'])
 if z['returncode']==0:
  saved=io.read(root+'/09_observation.json');assert saved['observations']==o['observations'] and saved['visible_literals']==o['visible_literals'];assert io.local(root+'/stop.json').exists()==(label!='COMPLETE')
 readers.append(dict(mode=label,returncode=z['returncode'],child_ended=True))
observations=[o]+[{**o,'PDF_page':n,'figure_regions':[],'visible_literals':[]} for n in pages[1:]];ref=lambda j:dict(PDF_page=9,literal_index=j,text=o['visible_literals'][j]['text'])
first=dict(region_id='P09-G01',panel_id='a',locators=[dict(reference=ref(0),precision='FOLIO_AND_LOCUS_OR_ANNOTATION_ID')],annotation_label=ref(1),annotation_unit='GRAPHIC_TYPE',unit_support=ref(1),source_frame_identity=None,association_note='Synthetic source only, not a native locus or physical truth.')
second=dict(region_id='P09-G01',panel_id='b',locators=[],annotation_label=None,annotation_unit='OTHER_OR_UNKNOWN',unit_support=None,source_frame_identity=None,association_note='Synthetic missing provenance retained.')
value=dict(panels=[first,second]);result=analyze(observations,value,pages);assert verify(observations,value,pages,result) and result['P2']['counts']['panels_with_HIGH_exact_locus']==1 and all(result['P2']['predictions'].values());cases.append('independent-source-inventory-counts-and-unknowns')
assert analyze([o],value,pages)['P2']['scope']=='PARTIAL_WINDOW_ONLY';cases.append('partial-window-not-wholepaperclaim')
for label,bad in [('missing',dict(panels=[first])),('duplicate',dict(panels=[first,first])),('wronglabel',copy.deepcopy(value)),('badunit',copy.deepcopy(value)),('badframe',copy.deepcopy(value))]:
 if label=='wronglabel':bad['panels'][0]['annotation_label']['text']='changed'
 if label=='badunit':bad['panels'][0]['annotation_unit']='PRIMITIVE_CHARACTER'
 if label=='badframe':bad['panels'][0]['source_frame_identity']=dict(reference=ref(0),identity_kind='GUESS',identity_value='fake')
 for fn in [lambda:analyze(observations,bad,pages),lambda:verify(observations,bad,pages,result)]:
  try:fn()
  except (AssertionError,ValueError,KeyError):pass
  else:raise AssertionError(label)
 cases.append('inventory-reject-'+label)
badobs=copy.deepcopy(observations);badobs[0]['visible_literals'][0]['confidence']='MEDIUM';low=analyze(badobs,value,pages);assert verify(badobs,value,pages,low) and low['P2']['counts']['panels_with_HIGH_exact_locus']==0;cases.append('MEDIUM-locus-not-promoted')
altered=copy.deepcopy(result);altered['P2']['counts']['declared_regions']+=1
try:verify(observations,value,pages,altered)
except AssertionError:cases.append('corrupted-summary-rejected')
else:raise AssertionError('counter')
assert choose([row,{**row,'PDF_page':10}],{},set(),False)==row;cases.append('fixed-first-view')
for observations_,intents,stopped in [({}, {9},False),({9:{'view_status':'TRUNCATED'}},{9},False),({},set(),True)]:
 try:choose([row],observations_,intents,stopped)
 except ValueError:cases.append('view-stop-pending-'+str(len(cases)))
 else:raise AssertionError('view')
controls=[]
for label,code,timeout,cap in [('success','print(1)',5,4096),('failure','raise SystemExit(7)',5,4096),('timeout','import time;time.sleep(5)',0.1,4096),('output_cap','from pathlib import Path;Path(r"'+str(io.local(OUT+'/capfolder/payload.bin'))+'").write_bytes(bytes(4096))',5,100)]:
 folder=OUT+'/capfolder' if label=='output_cap' else OUT+'/process_'+label+'_folder';io.local(folder).mkdir();z=render_owned([io.WORKER,'-X','utf8','-c',code],OUT+'/process_'+label,timeout,folder,cap);io.write(OUT+'/process_'+label+'_terminal.json',z);assert z['child_ended'] and z['timeout']==(label=='timeout') and z['output_cap_exceeded']==(label=='output_cap');controls.append(dict(mode=label,returncode=z['returncode'],timeout=z['timeout'],cap=z['output_cap_exceeded'],child_ended=True))
a=dict(script='tools/register_E847.py',worker_returncode=0,stop_reason=None,storage_events=[],started_utc='2000-01-01T00:00:00+00:00',finished_utc='2000-01-01T00:00:02+00:00');b={**a,'script':'tools/qualify_E847_v2.py','started_utc':'2000-01-01T00:00:03+00:00','finished_utc':'2000-01-01T00:00:04+00:00'};r=dict(utc='2000-01-01T00:00:01+00:00');assert validate(r,a,b);cases.append('prospective-guard-positive')
for key,v in [('script','BAD'),('worker_returncode',True),('worker_returncode',1),('storage_events',[154]),('stop_reason','DISK'),('started_utc','2000-01-01T00:00:03+00:00'),('started_utc','2000-01-01T00:00:00')]:
 try:validate(r,{**a,key:v},b)
 except (AssertionError,TypeError,ValueError):cases.append('guard-reject-'+str(len(cases)))
 else:raise AssertionError('guard')
io.write(io.BASE+'/qualification_v2.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,actual_stage_driver_cases=stages,actual_recorder_cases=readers,real_owned_render_process_cases=controls,negative_final_branches_qualified=True,no_real_source_metadata_render_or_views=True));print(json.dumps(dict(status='PASS',cases=len(cases),stages=8,recorders=len(readers))))
