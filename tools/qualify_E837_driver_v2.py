"""No-source correctness checks and staged negative admissions."""
from pathlib import Path
import sys,os,json,copy,hashlib
from unittest.mock import patch
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E837_io as io,E837_contract as p,E837_reference as q,run_E837_v2 as run,audit_E837_v2 as audit
from tools.E837_preflight_v2 import validate
OUT=io.BASE+'/qualification_v2';cases=[];stages=[]
assert p.SIZE==q.SIZE==163508 and p.MD5==q.MD5=='c7d56f0d87122337ac38495b83253d81';cases.append('actual-registered-constants')
good=b'%PDF-1.4\nSYNTHETIC SOURCE-FREE BYTES\n%%EOF\n'
# Fixture size/hash are explicitly injected in both predicates; actual constants
# above are checked separately against registration, never source-fitted.
p.SIZE=q.SIZE=len(good);p.MD5=q.MD5=hashlib.md5(good).hexdigest()
def receipt():return dict(url=p.URL,resolved_url=p.URL,status=200,method='GET',request_attempts=1,headers_sent=run.HEADERS,redirects_followed=0,credentials_or_cookies=False,proxy_handler='EMPTY_DIRECT_NO_PROXY',content_type='application/pdf',content_encoding='identity',error=None,stream=dict(complete=True,eof_seen=True,termination='eof',exception=None,declared_length_matches=True))
def check(name,r,b,okay):
 a=p.analyze(r,b);assert a==q.analyze(r,b),(name,a,q.analyze(r,b));assert (a['P1']=='CHECKSUM_MATCHED_PDF_ENTITY_ONLY')==okay;cases.append(name)
check('positive',receipt(),good,True)
for key,v in [('status',True),('status',403),('status',302),('resolved_url',p.URL+'/'),('content_type','text/html'),('content_encoding','gzip'),('error','outer')]:
 r=receipt();r[key]=v;check('entity-'+key+str(v),r,good,False)
for key,v in [('complete',False),('eof_seen',1),('termination','byte_cap'),('declared_length_matches',False),('declared_length_matches',1),('exception',{'fixture':1})]:
 r=receipt();r['stream'][key]=v;check('stream-'+key,r,good,False)
for name,b in [('MD5',good.replace(b'SYNTHETIC',b'synthetic')),('size',good+b'x'),('cap',b'x'*(p.CAP+1))]:check('bytes-'+name,receipt(),b,False)
for name,b in [('header',good.replace(b'%PDF-',b'XXXXX')),('trailer',good.replace(b'%%EOF',b'XXXXX'))]:
 p.MD5=q.MD5=hashlib.md5(b).hexdigest();check('isolated-envelope-'+name,receipt(),b,False)
p.MD5=q.MD5=hashlib.md5(good).hexdigest()
for whitespace in [b'',b' ',b'\t\r\n\v\f']:
 b=good.rstrip()+whitespace;p.SIZE=q.SIZE=len(b);p.MD5=q.MD5=hashlib.md5(b).hexdigest();check('terminal-whitespace-'+str(len(cases)),receipt(),b,True)
p.SIZE=q.SIZE=len(good);p.MD5=q.MD5=hashlib.md5(good).hexdigest()
plan=dict(url=p.URL,method='GET',max_GETs=1,byte_cap=p.CAP,no_redirect=True)
for key,v in [('max_GETs',True),('byte_cap',True),('no_redirect',False),('url',p.URL+'/'),('extra',1)]:
 x={**plan,key:v}
 for f in [p.plan,q.plan]:
  try:f(x)
  except ValueError:pass
  else:raise AssertionError(key)
 cases.append('plan-reject-'+key)
assert p.plan(plan) and q.plan(plan);cases.append('plan-positive')
saved=(io.R,io.verify,io.owned,audit.R)
for mode in ['good','bad_MD5','bad_size','bad_header','bad_trailer','denial','redirect','HTML','cap','length','outer_error','worker_failed','checker_failed','deadline']:
 root=R/OUT/('stage_'+mode)
 for folder in [io.BASE,'data/metadata','logs/storage_resume_2026_10_03','tmp','cache']:(root/folder).mkdir(parents=True,exist_ok=True)
 io.R=root;io.verify=lambda:None;audit.R=root
 try:
  io.write('data/metadata/E837_preregistration.json',dict(bindings={}))
  io.write('data/metadata/E837_code_freeze.json',dict(utc='2000-01-01T00:00:00+00:00',bindings={},runtime_files=[],SYNTHETIC_CHRONOLOGY=True))
  io.write(io.BASE+'/qualification.json',dict(status='PASS',negative_final_branches_qualified=True,SYNTHETIC=True))
  io.write('data/metadata/E837_network_permission.json',dict(sandbox_permissions='require_escalated',trusted_tool_call_not_independent_cryptographic_or_human_proof=True,page_read_or_contact_authorized_by_this_record=False,SYNTHETIC=True))
  def guard(tag,start=None):
   io.write('logs/storage_resume_2026_10_03/'+tag+'_guard.json',dict(started_utc=start or io.now(),finished_utc=io.now(),worker_pid=os.getpid(),worker_returncode=0,stop_reason=None,storage_events=[],SYNTHETIC=True))
   io.local('logs/storage_resume_2026_10_03/'+tag+'.log').write_text('SOURCE_FREE\n')
  for tag in ['E837_registration_v1','E837_qualification_v2','E837_freeze_v1']:guard(tag)
  def injected(command,stem,timeout):
   io.write(stem+'_launch.json',dict(utc=io.now(),command=command,child_pid=os.getpid(),parent_pid=os.getpid(),timeout_seconds=timeout,SYNTHETIC=True));rc=0
   if stem.endswith('/network'):
    io.write(run.OUT+'/network_start.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getpid(),url=p.URL,request_attempts=1,SYNTHETIC=True))
    if mode=='worker_failed':rc=1
    else:
     body=good;rr=receipt();rr['utc']=io.now()
     if mode=='bad_MD5':body=good.replace(b'SYNTHETIC',b'synthetic')
     elif mode=='bad_size':body=good+b'x'
     elif mode=='bad_header':body=good.replace(b'%PDF-',b'XXXXX')
     elif mode=='bad_trailer':body=good.replace(b'%%EOF',b'XXXXX')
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
  guard('E837_pipeline_v1',t);audit.final();a=io.read(io.BASE+'/independent_audit.json')
  assert (a['P0']=='PARTIAL_REQUIRED_STAGE_UNRUN')==(mode in ['worker_failed','checker_failed','deadline'])
  if a['gates']:assert (a['gates']['P1']=='CHECKSUM_MATCHED_PDF_ENTITY_ONLY')==(mode=='good')
  stages.append(dict(case=mode,P0=a['P0'],actual_staged_functions=True,synthetic_child_guards_and_receipts=True))
 finally:io.R,io.verify,io.owned,audit.R=saved
controls=[]
for name,command,timeout,rc,timed in [('success',[sys.executable,'-c','print(1)'],10,0,False),('failure',[sys.executable,'-c','raise SystemExit(7)'],10,7,False),('timeout',[sys.executable,'-c','import time;time.sleep(3)'],0.1,None,True)]:
 x=io.owned(command,OUT+'/real_'+name,timeout);io.write(OUT+'/real_'+name+'_supervisor.json',x);assert x['child_ended'] and x['timeout']==timed and (rc is None or x['returncode']==rc);controls.append(dict(case=name,returncode=x['returncode'],timeout=x['timeout'],child_ended=x['child_ended']))
reg={'utc':'2026-01-01T00:00:01+00:00'};a=dict(script='tools/register_E837.py',worker_returncode=0,storage_events=[],stop_reason=None,started_utc='2026-01-01T00:00:00+00:00',finished_utc='2026-01-01T00:00:02+00:00');b={**a,'script':'tools/qualify_E837_v2.py','started_utc':'2026-01-01T00:00:03+00:00','finished_utc':'2026-01-01T00:00:04+00:00'}
assert validate(reg,a,b);cases.append('prospective-clean-guards')
for key,bad in [('script','wrong.py'),('worker_returncode',1),('storage_events',[154]),('stop_reason','STORAGE'),('started_utc','2025-01-01T00:00:00+00:00')]:
 try:validate(reg,a,{**b,key:bad})
 except AssertionError:cases.append('prospective-reject-'+key)
 else:raise AssertionError(key)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',checks=cases,actual_stage_driver_cases=stages,actual_owned_process_controls=controls,negative_final_branches_qualified=True,no_network=True,no_source_or_native_data=True,fixture_size_MD5_injected_not_source_fitted=True,shared_stdlib_and_injected_process_limits=True))
print(json.dumps(dict(checks=len(cases),stage_cases=len(stages),real_controls=len(controls),status='PASS')))
