"""Generated metadata truth, staged functions, real owned-process controls; no source."""
from pathlib import Path
import sys,os,json,copy,hashlib
from unittest.mock import patch
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from pypdf import PdfWriter
from pypdf.generic import NameObject,TextStringObject
from tools import E840_io as io,E840_contract as p,E840_reference as q,run_E840 as run,audit_E840 as audit,E840_reader as reader
from tools.E840_preflight import validate
OUT=io.BASE+'/qualification';cases=[];fixtures={}
def create(name,kind):
 w=PdfWriter()
 for _ in range(36 if kind=='wrong_count' else 37):w.add_blank_page(width=100,height=140)
 expected=None
 if kind in ['good','named']:
  root=w.add_outline_item('9 Initial sequences',3);w.add_outline_item('méthode α',4,parent=root);w.add_outline_item('10 String model',5)
  expected=[dict(level=1,title='9 Initial sequences',PDF_page=4),dict(level=2,title='méthode α',PDF_page=5),dict(level=1,title='10 String model',PDF_page=6)]
  if kind=='named':
   w.add_named_destination('section-target',3);root.get_object()['/A'].get_object()[NameObject('/D')]=TextStringObject('section-target')
 elif kind=='unknown':w.add_outline_item('unresolved',None)
 elif kind=='long_title':w.add_outline_item('x'*501,0)
 elif kind=='too_many':
  for j in range(201):w.add_outline_item('row'+str(j),0)
 elif kind=='too_deep':
  parent=None
  for j in range(13):parent=w.add_outline_item('nested'+str(j),0,parent=parent)
 elif kind=='total_titles':
  for j in range(41):w.add_outline_item(str(j).ljust(500,'x'),0)
 path=io.local(OUT+'/'+name+'.pdf')
 with path.open('xb') as f:w.write(f)
 return path,expected
for name in ['good','named','empty','unknown','wrong_count','long_title','too_many','too_deep','total_titles']:
 path,truth=create(name,name);values=[]
 for f in [p.inspect,q.inspect]:
  try:values.append(f(path))
  except Exception as e:values.append(dict(REJECT=type(e).__name__))
 if name in ['wrong_count','long_title','too_many','too_deep','total_titles']:assert all('REJECT' in v for v in values),(name,values)
 else:
  assert all('REJECT' not in v for v in values),(name,values)
  a=p.compare(*values);assert a==audit.compare(*values)
  if truth is not None:assert a['common_map']['rows']==truth,(name,a,truth)
  if name=='empty':assert a['P1']=='EMPTY_OUTLINE_METADATA'
  if name=='unknown':assert a['P1']=='NOT_READY_OR_UNKNOWN'
  fixtures[name]=(path,values)
 cases.append('actual-two-parser-'+name)
base=fixtures['good'][1]
for mode in ['agree','different_title','different_page','unknown','boolean_index','boolean_level','bad_page','false_complete','title_bound']:
 vals=copy.deepcopy(base)
 if mode=='different_title':vals[1]['outline_rows'][0]['title']='other';vals[1]['total_title_characters']=sum(len(x['title']) for x in vals[1]['outline_rows'])
 elif mode=='different_page':vals[1]['outline_rows'][0]['PDF_page']=7
 elif mode=='unknown':vals[1]['outline_rows'][0].update(PDF_page=None,destination_status='UNKNOWN_DESTINATION')
 elif mode=='boolean_index':vals[1]['outline_rows'][0]['index']=False
 elif mode=='boolean_level':vals[1]['outline_rows'][0]['level']=True
 elif mode=='bad_page':vals[1]['outline_rows'][0]['PDF_page']=38
 elif mode=='false_complete':vals[1]['complete']=False
 elif mode=='title_bound':vals[1]['outline_rows'][0]['title']='x'*501
 result=[]
 for f in [p.compare,audit.compare]:
  try:result.append(f(*vals))
  except AssertionError:result.append('REJECT')
 assert result[0]==result[1],(mode,result)
 if mode=='agree':assert result[0]['P1']=='OUTLINE_MAP_METADATA_ONLY'
 elif mode in ['different_title','different_page','unknown']:assert result[0]['P1']=='NOT_READY_OR_UNKNOWN'
 else:assert result[0]=='REJECT'
 cases.append('projection-'+mode)
saved=(io.R,io.verify,io.owned,audit.R);stages=[]
for mode in ['good','empty','disagreement','producer_failed','reference_failed','deadline','missing_stage']:
 root=R/OUT/('stage_'+mode)
 for folder in [io.BASE,'data/metadata','logs/storage_resume_2026_10_03','tmp','cache','tools']:(root/folder).mkdir(parents=True,exist_ok=True)
 for name in ['E840_io.py','E840_worker.py','E840_contract.py','E840_reference.py']:(root/'tools'/name).write_bytes((R/'tools'/name).read_bytes())
 source='fixture.pdf';(root/source).write_bytes(fixtures['empty' if mode=='empty' else 'good'][0].read_bytes())
 io.R=root;io.verify=lambda:None;audit.R=root
 try:
  io.write('data/metadata/E840_preregistration.json',dict(source_path=source,source_sha256=io.sha(source),bindings={}))
  io.write('data/metadata/E840_code_freeze.json',dict(utc='2000-01-01T00:00:00+00:00',bindings={},runtime_files=[],SYNTHETIC=True))
  io.write(io.BASE+'/qualification.json',dict(status='PASS',negative_final_branches_qualified=True,SYNTHETIC=True))
  def guard(tag,start=None):
   io.write('logs/storage_resume_2026_10_03/'+tag+'_guard.json',dict(started_utc=start or io.now(),finished_utc=io.now(),worker_pid=os.getpid(),worker_returncode=0,stop_reason=None,storage_events=[],SYNTHETIC=True));io.local('logs/storage_resume_2026_10_03/'+tag+'.log').write_text('SOURCE_FREE\n')
  for tag in ['E840_registration_v1','E840_qualification_v1','E840_freeze_v1']:guard(tag)
  def inject(command,stem,timeout):
   parser=command[4];synthetic=(mode in ['deadline','producer_failed'] and parser=='producer') or (mode in ['disagreement','reference_failed','missing_stage'] and parser=='reference')
   if not synthetic:return saved[2](command,stem,timeout)
   io.write(stem+'_launch.json',dict(utc=io.now(),command=command,child_pid=os.getpid(),parent_pid=os.getpid(),timeout_seconds=timeout,SYNTHETIC=True))
   rc=7 if mode in ['producer_failed','reference_failed'] else 0
   if rc==0 and mode!='missing_stage':
    value=copy.deepcopy(base[0] if parser=='producer' else base[1])
    if mode=='disagreement':value['outline_rows'][0]['title']='changed';value['total_title_characters']=sum(len(x['title']) for x in value['outline_rows'])
    io.write(stem+'.json',dict(utc=io.now(),source_sha256=io.sha(source),value=value,SYNTHETIC=True))
   out=dict(utc=io.now(),command=command,child_pid=os.getpid(),parent_pid=os.getpid(),returncode=rc,timeout=False,child_ended=True,SYNTHETIC=True)
   for label in ['stdout','stderr']:
    path=stem+'_'+label+'.bin';io.local(path).write_bytes(b'');out[label+'_raw']=dict(path=path,sha256=io.sha(path),bytes=0)
   return out
  io.owned=inject;started=io.now();exception=None
  try:
   if mode=='deadline':
    with patch.object(run.time,'monotonic',side_effect=[0,0,91,92]):run.main()
   else:run.main()
  except FileNotFoundError as e:assert mode=='missing_stage';exception=type(e).__name__
  guard('E840_pipeline_v1',started)
  if mode=='missing_stage':
   assert exception=='FileNotFoundError'
   try:audit.final()
   except FileNotFoundError:pass
   else:raise AssertionError('missing stage accepted')
   assert not io.local(io.BASE+'/independent_audit.json').exists();P0='FINAL_REJECTED_MISSING_STAGE'
  else:
   audit.final();a=io.read(io.BASE+'/independent_audit.json');P0=a['P0'];assert (P0=='PARTIAL_REQUIRED_STAGE_UNRUN')==(mode in ['producer_failed','reference_failed','deadline'])
   if mode=='disagreement':assert a['comparison']['P1']=='NOT_READY_OR_UNKNOWN'
  stages.append(dict(case=mode,P0=P0,actual_pipeline_final_functions=True,synthetic_guards=True,transport_injected_for_negative_branch=mode not in ['good','empty'],actual_two_owned_parser_workers=mode in ['good','empty']))
 finally:io.R,io.verify,io.owned,audit.R=saved

readers=[]
for mode in ['small','empty','partial_stop']:
 root=R/OUT/('reader_'+mode);(root/io.BASE).mkdir(parents=True);io.R=root;io.verify=lambda:None
 try:
  rows=[] if mode=='empty' else [{'title':'x'*90,'level':1,'PDF_page':4}]*100 if mode=='partial_stop' else [{'title':'fixture','level':1,'PDF_page':4}]
  io.write(io.BASE+'/independent_audit.json',dict(P0='PASS_SCOPED_PROVENANCE',comparison=dict(P1='EMPTY_OUTLINE_METADATA' if not rows else 'OUTLINE_MAP_METADATA_ONLY',common_map=dict(page_count=37,rows=rows)),bindings={}))
  reader.prepare();plan=io.read(reader.B+'/plan.json');reader.view(0);reader.record(0,'PARTIAL' if mode=='partial_stop' else 'COMPLETE')
  if mode=='partial_stop':
   assert plan['chunks']>1
   try:reader.view(1)
   except AssertionError:pass
   else:raise AssertionError('partial allowed next view')
  try:reader.view(0)
  except FileExistsError:pass
  else:raise AssertionError('duplicate intent')
  readers.append(mode)
 finally:io.R,io.verify=saved[:2]
assert reader.projection(dict(P0='PARTIAL_REQUIRED_STAGE_UNRUN',comparison=None))=='';cases.append('partial-no-ledger')
try:reader.projection(dict(P0='PASS_SCOPED_PROVENANCE',comparison=dict(P1='OUTLINE_MAP_METADATA_ONLY',common_map={'pad':'x'*40001})))
except ValueError:cases.append('reading-cap')
else:raise AssertionError('reading cap')
controls=[]
for name,command,timeout,rc,timed in [('success',[sys.executable,'-c','print(1)'],10,0,False),('failure',[sys.executable,'-c','raise SystemExit(7)'],10,7,False),('timeout',[sys.executable,'-c','import time;time.sleep(3)'],.1,None,True)]:
 x=io.owned(command,OUT+'/real_'+name,timeout);io.write(OUT+'/real_'+name+'_supervisor.json',x);assert x['child_ended'] and x['timeout']==timed and (rc is None or x['returncode']==rc);controls.append(name)
rr=dict(utc='2026-01-01T00:00:01+00:00');rg=dict(script='tools/register_E840.py',worker_returncode=0,storage_events=[],stop_reason=None,started_utc='2026-01-01T00:00:00+00:00',finished_utc='2026-01-01T00:00:02+00:00');qg={**rg,'script':'tools/qualify_E840.py','started_utc':'2026-01-01T00:00:03+00:00','finished_utc':'2026-01-01T00:00:04+00:00'}
assert validate(rr,rg,qg);cases.append('actual-preflight-contract')
for k,v in [('script','wrong'),('worker_returncode',1),('storage_events',[154]),('stop_reason','STOP'),('started_utc','2025-12-31T23:59:59+00:00')]:
 try:validate(rr,rg,{**qg,k:v})
 except AssertionError:cases.append('preflight-reject-'+k)
 else:raise AssertionError(k)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',cases=cases,case_count=len(cases),actual_stage_driver_cases=stages,actual_reader_cases=readers,real_owned_process_controls=controls,negative_final_branches_qualified=True,source_free=True,no_network_or_source_body=True,synthetic_receipts_disclosed=True))
print(json.dumps(dict(status='PASS',cases=len(cases),stages=len(stages),readers=len(readers),real_controls=len(controls))))
