"""Finite source-free predicates, actual staged functions, real owned-process controls."""
from pathlib import Path
import sys,os,json,copy,hashlib
from unittest.mock import patch
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E836_io as io,E836_contract as p,E836_reference as q
from tools import run_E836 as run,audit_E836 as audit,E836_reader as reader
from tools.E836_preflight import validate
OUT=io.BASE+'/qualification';cases=[];stages=[]
def check(name,a,b,expected=None):
 assert a==b,(name,a,b)
 if expected is not None:assert a==expected,(name,a,expected)
 cases.append(name)
def value():return dict(id=23113674,metadata=dict(title=p.TITLE,description='FORBIDDEN DESCRIPTION',creators=[{'name':'SYNTHETIC'}],access_right=None),files=[dict(key='synthetic.txt',size=10,checksum='md5:fixture',unknown={'raw':True})])
def receipt():return dict(url=p.URL,resolved_url=p.URL,status=200,method='GET',request_attempts=1,headers_sent=run.HEADERS,redirects_followed=0,credentials_or_cookies=False,proxy_handler='EMPTY_DIRECT_NO_PROXY',content_type='application/json',content_encoding='identity',error=None,stream=dict(complete=True,eof_seen=True,termination='eof',exception=None,declared_length_matches=True))
good=json.dumps(value()).encode();r=receipt()
check('positive-value',p.analyze(r,good),q.analyze(r,good));assert p.analyze(r,good)['P3']=='FILE_INVENTORY_METADATA_ONLY'
for key,v in [('status',True),('status',403),('status',302),('resolved_url',p.URL+'/'),('content_type','text/html'),('content_encoding','gzip'),('error','outer-error')]:
 x=copy.deepcopy(r);x[key]=v;check('entity-'+key+str(v),p.entity_ready(x,good),q.entity_ready(x,good),False)
for key,v in [('complete',False),('eof_seen',1),('termination','byte_cap'),('declared_length_matches',False),('declared_length_matches',1),('exception',{'type':'fixture'})]:
 x=copy.deepcopy(r);x['stream'][key]=v;check('stream-'+key,p.entity_ready(x,good),q.entity_ready(x,good),False)
for b in [b'<html>fixture',b'CAPTCHA',b'access denied',b'javascript required',b'x'*(p.CAP+1)]:check('body-'+str(len(cases)),p.entity_ready(r,b),q.entity_ready(r,b),False)
for b in [b'{',b'{"x":1,"x":2}',b'{"x":NaN}',b'{"x":1e9999}',b'\xef\xbb\xbf{}',b'\xff',b'[]',b'null']:
 check('strict-'+str(len(cases)),p.analyze(r,b),q.analyze(r,b));assert p.analyze(r,b)['P3']=='NOT_READY'
for mode in ['map','string_id','wrong_id','bool_id','padded_id','wrong_title','metadata_missing','files_missing','files_too_many','bad_size','bool_size','checksum_missing','name_missing','map_key_mismatch','typed_unknowns','provider_error']:
 x=value()
 if mode=='map':x['files']={'entries':{'a/~b':dict(size=0,checksum='sha256:fixture')}}
 elif mode=='string_id':x['id']='23113674'
 elif mode=='wrong_id':x['id']=1
 elif mode=='bool_id':x['id']=True
 elif mode=='padded_id':x['id']='023113674'
 elif mode=='wrong_title':x['metadata']['title']+=' '
 elif mode=='metadata_missing':del x['metadata']
 elif mode=='files_missing':del x['files']
 elif mode=='files_too_many':x['files']=[x['files'][0]]*2001
 elif mode=='bad_size':x['files'][0]['size']=-1
 elif mode=='bool_size':x['files'][0]['size']=True
 elif mode=='checksum_missing':del x['files'][0]['checksum']
 elif mode=='name_missing':del x['files'][0]['key']
 elif mode=='map_key_mismatch':x['files']={'entries':{'a':dict(key='b',size=1,checksum='x')}}
 elif mode=='typed_unknowns':x['metadata'].update(license=False,access={'status':'unknown'},doi=None)
 elif mode=='provider_error':x['error']='source-error'
 a=p.analyze(r,json.dumps(x).encode());check('schema-'+mode,a,q.analyze(r,json.dumps(x).encode()))
 assert (a['P3']=='FILE_INVENTORY_METADATA_ONLY')==(mode in ['map','string_id','typed_unknowns'])
 if mode=='map':assert a['file_records'][0]['source_JSON_pointer']=='/files/entries/a~1~0b'
plan=dict(url=p.URL,method='GET',max_GETs=1,byte_cap=p.CAP,no_redirect=True)
for mode in ['good','bool_count','bool_cap','false_redirect','extra','wrong_URL']:
 x=copy.deepcopy(plan)
 if mode=='bool_count':x['max_GETs']=True
 elif mode=='bool_cap':x['byte_cap']=True
 elif mode=='false_redirect':x['no_redirect']=False
 elif mode=='extra':x['retry']=True
 elif mode=='wrong_URL':x['url']+='/'
 for f in [p.plan,q.plan]:
  try:okay=f(x)
  except ValueError:okay=False
  assert bool(okay)==(mode=='good')
 cases.append('plan-'+mode)
v=p.analyze(r,good);text=reader.projection(dict(P0='PASS_SCOPED_PROVENANCE',gates=v));assert 'FORBIDDEN DESCRIPTION' not in text and 'synthetic.txt' in text and text.isascii();cases.append('reader-whitelist')
assert reader.projection(dict(P0='PARTIAL_REQUIRED_STAGE_UNRUN',gates=v))=='';cases.append('reader-partial-closed')
assert reader.projection(dict(P0='PASS_SCOPED_PROVENANCE',gates=p.failed('x'))) == '';cases.append('reader-negative-closed')
try:reader.projection(dict(P0='PASS_SCOPED_PROVENANCE',gates={**v,'file_records':[{'raw':'x'*100001}]}))
except ValueError:cases.append('reader-cap-reject')
else:raise AssertionError('cap')

# Actual run.main/entity/final in isolated project-local trees. Only the child
# transport is injected. Process PIDs/guards/timing are synthetic, not host evidence.
saved=(io.R,io.verify,io.owned,audit.R)
for mode in ['legacy','map','wrong_identity','bad_JSON','bad_schema','denial','redirect','HTML','cap','length','outer_error','worker_failed','checker_failed','deadline']:
 root=R/OUT/('stage_'+mode)
 for folder in [io.BASE,'data/metadata','logs/storage_resume_2026_10_03','tmp','cache']:(root/folder).mkdir(parents=True,exist_ok=True)
 io.R=root;io.verify=lambda:None;audit.R=root
 try:
  io.write('data/metadata/E836_preregistration.json',dict(bindings={}))
  io.write('data/metadata/E836_code_freeze.json',dict(utc=io.now(),bindings={},runtime_files=[]))
  io.write(io.BASE+'/qualification.json',dict(status='PASS',negative_final_branches_qualified=True,SYNTHETIC=True))
  io.write('data/metadata/E836_network_permission.json',dict(sandbox_permissions='require_escalated',trusted_tool_call_not_independent_cryptographic_or_human_proof=True,file_download_or_contact_authorized_by_this_record=False,SYNTHETIC=True))
  def guard(tag,start=None):
   io.write('logs/storage_resume_2026_10_03/'+tag+'_guard.json',dict(started_utc=start or io.now(),finished_utc=io.now(),worker_pid=os.getpid(),worker_returncode=0,stop_reason=None,storage_events=[],SYNTHETIC=True))
   io.local('logs/storage_resume_2026_10_03/'+tag+'.log').write_text('SOURCE_FREE\n')
  for tag in ['E836_registration_v1','E836_qualification_v1','E836_freeze_v1']:guard(tag)
  def injected(command,stem,timeout):
   io.write(stem+'_launch.json',dict(utc=io.now(),command=command,child_pid=os.getpid(),parent_pid=os.getpid(),timeout_seconds=timeout,SYNTHETIC=True))
   rc=0
   if stem.endswith('/network'):
    io.write(run.OUT+'/network_start.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getpid(),url=p.URL,request_attempts=1,SYNTHETIC=True))
    if mode=='worker_failed':rc=1
    else:
     body=good;rr=receipt();rr['utc']=io.now()
     if mode=='map':x=value();x['files']={'entries':{'fixture':dict(size=1,checksum='fixture')}};body=json.dumps(x).encode()
     elif mode=='wrong_identity':x=value();x['id']=1;body=json.dumps(x).encode()
     elif mode=='bad_JSON':body=b'{'
     elif mode=='bad_schema':x=value();x['files']={};body=json.dumps(x).encode()
     elif mode=='denial':rr['status']=403
     elif mode=='redirect':rr['status']=302
     elif mode=='HTML':rr['content_type']='text/html';body=b'<html>fixture</html>'
     elif mode=='cap':body=b'x'*p.CAP;rr['stream'].update(complete=False,eof_seen=False,termination='byte_cap')
     elif mode=='length':rr['stream']['declared_length_matches']=False
     elif mode=='outer_error':rr.update(error='fixture',body_path=None,stream=None)
     if mode!='outer_error':
      path=run.RAW+'/00_entity.bin';io.local(path).write_bytes(body);rr.update(body_path=path,bytes=len(body),sha256=io.sha(path))
      ep=path+'.errors.json';io.write(ep,dict(graphs=[]));rr['stream'].update(retained_bytes=len(body),sha256=io.sha(path),error_graph_path=ep,error_graph_sha256=io.sha(ep),automatic_retry=False,unclassified_error_fragments_appended_to_entity=False,strict_wire_framing_validation_claimed=False)
     else:
      ep=run.RAW+'/00_outer_error.json';io.write(ep,dict(SYNTHETIC=True));rr['outer_error_graph']=dict(path=ep,sha256=io.sha(ep))
     rr['finished_utc']=io.now();io.write(run.OUT+'/receipt.json',rr)
   elif mode=='checker_failed':rc=1
   else:audit.entity()
   out=dict(utc=io.now(),command=command,child_pid=os.getpid(),parent_pid=os.getpid(),returncode=rc,timeout=False,child_ended=True,SYNTHETIC=True)
   for label in ['stdout','stderr']:
    path=stem+'_'+label+'.bin';io.local(path).write_bytes(b'');out[label+'_raw']=dict(path=path,sha256=io.sha(path),bytes=0)
   return out
  io.owned=injected;t=io.now()
  if mode=='deadline':
   with patch.object(run.time,'monotonic',side_effect=[0,0,151,152]):run.main()
  else:run.main()
  guard('E836_pipeline_v1',t);audit.final();a=io.read(io.BASE+'/independent_audit.json')
  assert (a['P0']=='PARTIAL_REQUIRED_STAGE_UNRUN')==(mode in ['worker_failed','checker_failed','deadline'])
  assert io.read(run.OUT+'/summary.json')['owned_children_started']==(1 if mode in ['worker_failed','deadline'] else 2)
  if mode in ['legacy','map']:assert a['gates']['P3']=='FILE_INVENTORY_METADATA_ONLY'
  elif mode not in ['worker_failed','checker_failed','deadline']:assert a['gates']['P3']=='NOT_READY'
  stages.append(dict(case=mode,P0=a['P0'],actual_staged_functions=True,synthetic_child_guards_and_receipts=True))
 finally:io.R,io.verify,io.owned,audit.R=saved

reader_cases=[]
for mode in ['complete','negative','partial_stop']:
 root=R/OUT/('reader_'+mode);(root/io.BASE).mkdir(parents=True)
 io.R=root;io.verify=lambda:None
 try:
  gates=p.analyze(r,good) if mode!='negative' else p.failed('fixture')
  io.write(io.BASE+'/independent_audit.json',dict(P0='PASS_SCOPED_PROVENANCE',gates=gates,bindings={}))
  reader.prepare();rp=io.read(reader.B+'/plan.json');assert rp['chunks']==(0 if mode=='negative' else 1)
  if rp['chunks']:
   reader.view(0);reader.record(0,'PARTIAL' if mode=='partial_stop' else 'COMPLETE')
   try:reader.view(0)
   except FileExistsError:pass
   else:raise AssertionError('view retry')
  reader_cases.append(dict(case=mode,chunks=rp['chunks'],actual_reader_functions=True))
 finally:io.R,io.verify=saved[:2]
controls=[]
for name,command,timeout,rc,timed in [('success',[sys.executable,'-c','print(1)'],10,0,False),('failure',[sys.executable,'-c','raise SystemExit(7)'],10,7,False),('timeout',[sys.executable,'-c','import time;time.sleep(3)'],0.1,None,True)]:
 x=io.owned(command,OUT+'/real_'+name,timeout);io.write(OUT+'/real_'+name+'_supervisor.json',x)
 assert x['child_ended'] and x['timeout']==timed and (rc is None or x['returncode']==rc)
 controls.append(dict(case=name,returncode=x['returncode'],timeout=x['timeout'],child_ended=x['child_ended']))
reg={'utc':'2026-01-01T00:00:01+00:00'};a=dict(script='tools/register_E836.py',worker_returncode=0,storage_events=[],stop_reason=None,started_utc='2026-01-01T00:00:00+00:00',finished_utc='2026-01-01T00:00:02+00:00');b={**a,'script':'tools/qualify_E836.py','started_utc':'2026-01-01T00:00:03+00:00','finished_utc':'2026-01-01T00:00:04+00:00'}
assert validate(reg,a,b);cases.append('prospective-clean-guards')
for key,bad in [('script','wrong.py'),('worker_returncode',1),('storage_events',[154]),('stop_reason','STORAGE'),('started_utc','2025-01-01T00:00:00+00:00')]:
 try:validate(reg,a,{**b,key:bad})
 except AssertionError:cases.append('prospective-reject-'+key)
 else:raise AssertionError(key)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',checks=cases,actual_stage_driver_cases=stages,actual_reader_cases=reader_cases,actual_owned_process_controls=controls,negative_final_branches_qualified=True,no_network=True,no_source_or_native_data=True,shared_stdlib_and_injected_process_limits=True))
print(json.dumps(dict(checks=len(cases),stage_cases=len(stages),real_controls=len(controls),status='PASS')))
