from pathlib import Path
from http.client import HTTPResponse
from urllib.error import URLError
from datetime import datetime,timezone
import sys,os,json,io as bytesio,copy,hashlib,ast,contextlib
from types import SimpleNamespace
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E803_io as io,E803_contract as p,E803_reference as q
import tools.run_E803 as runner
import tools.audit_E803 as audit
import tools.read_E803_ledger as reader
import tools.view_E803_next as viewer
import src.corpus.http_entity_retention as retention
import src.corpus.retained_transfer as transfer
O='results/E803/v1/qualification_v2';(R/O).mkdir(parents=True,exist_ok=False);cases=[]
def eq(name,a,b):assert a==b,(name,a,b);cases.append(name)
eq('URL',p.query_url(),q.expected_url());assert p.query_url()==io.read('data/metadata/E803_preregistration.json')['URL']
fixed=dict(url=p.query_url(),method='GET',max_GETs=1,byte_cap=p.CAP,no_redirect=True)
for v,good in [(fixed,True),({},False),({**fixed,'max_GETs':2},False),({**fixed,'url':p.query_url()+'&page=2'},False),({**fixed,'no_redirect':False},False)]:
 for fn in [p.plan,q.plan]:
  try:fn(v)
  except ValueError:assert not good
  else:assert good
 cases.append('plan'+str(len(cases)))
row=dict(identifier='a',title='The art of stenographie',creator='Willis, John, stenographer',date='1638')
for field,value,expected in [('identifier','a',True),('identifier','.',False),('identifier','..',False),('identifier','a/b',False),('identifier','a%2fb',False),('identifier','é',False),('identifier',['a'],False),('title',['Other','STENOGRAPHIE'],True),('title',['Stenographie',7],False),('title',None,False),('creator','John\tWillis',True),('creator','WILLIS,JOHN',True),('creator','Willis, Johnathan',False),('creator','JohnWillis',False),('creator','Edmond Willis',False),('creator','J. Willis',False),('creator',['John','Willis'],False),('creator',['John Willis',False],False),('creator',['Other','John Willis'],True),('title','The art of ſtenographie',True),('creator','John WİLLİS',False)]:
 d={**row,field:value};eq('eligibility'+str(len(cases)),p.eligible(d),q.admissible(d));assert p.eligible(d)==expected
def cat(docs):return dict(responseHeader=dict(status=0,params=dict(source='SYNTHETIC')),response=dict(numFound=len(docs),start=0,docs=docs))
valid=cat([{**row,'creator':'Edmond Willis'},row,row,{**row,'identifier':'b'},{**row,'identifier':'c'},{**row,'identifier':'c'}])
eq('selection',p.catalogue(valid),q.catalogue(valid));assert p.catalogue(valid)['selected_identifiers']==['a','b'] and [x['selected_here'] for x in p.catalogue(valid)['records']]==[False,True,False,True,False,False]
for v in [cat([]),{},None,{'error':False},dict(valid,success=False),dict(valid,responseHeader=dict(status=False)),dict(valid,response=dict(numFound=True,start=0,docs=[])),dict(valid,response=dict(numFound=0,start=False,docs=[])),dict(valid,response=dict(numFound=1,start=0,docs=[row,row])),cat([row]*51),cat([None,[],1,'x',row])]:eq('schema'+str(len(cases)),p.catalogue(v),q.catalogue(v))
for raw in [b'{}',b'{"a":1,"a":2}',b'{"a":{"x":1,"x":2}}',b'NaN',b'{"x":Infinity}',b'{"x":1e309}',b'\xff',b'\xef\xbb\xbf{}',json.dumps(valid).encode()]:eq('strictJSON'+str(len(cases)),p.analyze(raw),q.analyze(raw))
receipt=dict(status=200,url=p.query_url(),resolved_url=p.query_url(),content_type='application/json',content_encoding='identity',error=None,stream=dict(complete=True,eof_seen=True,termination='eof',exception=None,automatic_retry=False,unclassified_error_fragments_appended_to_entity=False,declared_length_matches=True))
for key,value in [('status',403),('status',302),('resolved_url',p.query_url()+'/x'),('content_type','text/html'),('content_encoding','gzip'),('error','failure')]:
 d=copy.deepcopy(receipt);d[key]=value;eq('HTTP'+str(len(cases)),p.http_ready(d),q.accepted(d));assert not p.http_ready(d)
for key,value in [('complete',False),('eof_seen',False),('termination','byte_cap_unverified_end'),('exception',{}),('automatic_retry',True),('unclassified_error_fragments_appended_to_entity',True),('declared_length_matches',False),('declared_length_matches',0),('declared_length_matches',1),('declared_length_matches',None)]:
 d=copy.deepcopy(receipt);d['stream'][key]=value;eq('stream'+str(len(cases)),p.http_ready(d),q.accepted(d));assert p.http_ready(d)==(value is None)
for raw in [b'{}',b'<html>no</html>',b'<!DOCTYPE HTML>no',b'ClientChallenge',b'JavaScript is required',b'{"x":"captcha"}',b'x'*(p.CAP+1)]:eq('entitybody'+str(len(cases)),p.entity_ready(receipt,raw),q.entity_ready(receipt,raw))
for n in [0,99992,99993]:eq('reader-bound-'+str(n),p.payload(dict(x='a'*n)),q.payload(dict(x='a'*n)))
class Sock:
 def __init__(self,b):self.b=b
 def makefile(self,*a,**k):return bytesio.BytesIO(self.b)
class FakeOpen:
 def __init__(self,mode):self.mode=mode
 def open(self,request,timeout):
  assert request.full_url==p.query_url() and request.method=='GET' and timeout==45
  if self.mode=='outer_error':raise URLError('SYNTHETIC socket failure; no real network')
  body=json.dumps(cat([]) if self.mode=='empty' else valid).encode();mime='application/json';status='200 OK'
  if self.mode=='bad_json':body=b'{"a":1,"a":2}'
  elif self.mode=='challenge':body=b'ClientChallenge'
  elif self.mode=='html':body=b'<html>not metadata</html>';mime='text/html'
  elif self.mode=='html_with_JSON_MIME':body=b'<html>not metadata</html>'
  elif self.mode=='cap':body=b'x'*(p.CAP+1)
  elif self.mode=='redirect':status='302 Found'
  elif self.mode=='denial':status='403 Forbidden'
  length=len(body)+7 if self.mode=='length_mismatch' else len(body)
  wire=('HTTP/1.1 '+status+'\r\nContent-Type: '+mime+'\r\nContent-Length: '+str(length)+'\r\n\r\n').encode()+body
  response=HTTPResponse(Sock(wire));response.begin();response.geturl=lambda:p.query_url();return response
saved=(io.R,io.verify,io.owned,audit.R,retention.ROOT,transfer.ROOT,runner.build_opener,runner.os);drivers=[]
for mode in ['positive','empty','bad_json','challenge','html','html_with_JSON_MIME','cap','redirect','denial','length_mismatch','outer_error','worker_failed_before_start','entity_checker_failed']:
 root=R/O/('source_free_'+mode)
 for folder in ['data/metadata','tools','logs/storage_resume_2026_10_03']:(root/folder).mkdir(parents=True)
 for name in ['run_E803.py','audit_E803.py']:(root/'tools'/name).write_bytes((R/'tools'/name).read_bytes())
 io.R=root;io.verify=lambda:None;audit.R=root;retention.ROOT=transfer.ROOT=root;runner.build_opener=lambda *a,**k:FakeOpen(mode);runner.os=SimpleNamespace(getpid=os.getpid,getppid=os.getpid)
 try:
  io.write('data/metadata/E803_preregistration.json',dict(bindings={}))
  io.write('data/metadata/E803_code_freeze.json',dict(bindings={},runtime_files=[],qualification_guard_tag='E803_qualification_v2'))
  io.write('data/metadata/E803_network_permission.json',dict(sandbox_permissions='require_escalated',SYNTHETIC_NOT_AN_ACTUAL_PERMISSION_GRANT=True))
  def synthetic_owned(command,stem,timeout):
   io.write(stem+'_launch.json',dict(utc=io.now(),child_pid=os.getpid(),parent_pid=os.getpid(),command=command,timeout_seconds=timeout,SYNTHETIC_PROCESS_RECEIPT=True))
   rc=0
   if stem.endswith('/network'):
    if mode=='worker_failed_before_start':rc=7
    else:runner.worker()
   else:
    if mode=='entity_checker_failed':rc=7
    else:audit.entity()
   out=dict(utc=io.now(),child_pid=os.getpid(),parent_pid=os.getpid(),command=command,returncode=rc,timeout=False,child_ended=True,SYNTHETIC_PROCESS_RECEIPT=True)
   for label in ['stdout','stderr']:
    path=stem+'_'+label+'.bin';io.local(path).write_bytes(b'');out[label]='';out[label+'_UTF8_valid']=True;out[label+'_raw']=dict(path=path,bytes=0,sha256=hashlib.sha256(b'').hexdigest())
   return out
  io.owned=synthetic_owned
  capture=bytesio.StringIO()
  with contextlib.redirect_stdout(capture):runner.main()
  io.local('source_free_pipeline_stdout.txt').write_text(capture.getvalue(),encoding='utf8')
  summary=io.read(io.BASE+'/summary.json');actual_worker=mode!='worker_failed_before_start'
  for tag in ['E803_registration_v1','E803_qualification_v2','E803_freeze_v1','E803_pipeline_v1']:
   io.write('logs/storage_resume_2026_10_03/'+tag+'_guard.json',dict(worker_returncode=0,worker_pid=os.getpid(),stop_reason=None,storage_events=[],finished_utc=io.now(),SYNTHETIC_GUARD=True));(root/'logs/storage_resume_2026_10_03'/str(tag+'.log')).write_text('SYNTHETIC\n')
  audit.final();a=io.read('results/E803/v1/independent_audit.json')
  should_parse=mode in ['positive','empty','bad_json'];assert summary['parser_executed']==should_parse
  assert a['P0']==('PARTIAL_ENTITY_CHECKER_FAILED_OR_TIMEOUT' if mode=='entity_checker_failed' else 'PASS_SCOPED_PROVENANCE')
  if mode=='positive':assert a['analysis']['selected_identifiers']==['a','b']
  if mode=='empty':assert a['analysis']['P2']=='CATALOGUE_SCHEMA_ONLY' and a['analysis']['selected_identifiers']==[]
  if mode=='bad_json':assert a['analysis']['reason']=='STRICT_JSON_NOT_READY'
  if mode=='cap':assert io.local(io.RAW+'/00_entity.bin').stat().st_size==p.CAP and io.read(io.BASE+'/receipt.json')['stream']['termination']=='byte_cap_unverified_end'
  io.write('logs/storage_resume_2026_10_03/OP_E803_final_audit_v1_guard.json',dict(worker_returncode=0,stop_reason=None,storage_events=[],SYNTHETIC_GUARD=True))
  with contextlib.redirect_stdout(capture):reader.main()
  rp=io.read('results/E803/v1/catalogue_reading/plan.json');parts=[]
  for c in rp['chunks']:
   stream=bytesio.StringIO()
   with contextlib.redirect_stdout(stream):viewer.main()
   parts.append(stream.getvalue()[:-1])
  assert ''.join(parts)==q.payload(io.read(io.BASE+'/ledger.json'))[0] and len(parts)==len(rp['chunks'])
  try:viewer.main()
  except RuntimeError:pass
  else:raise AssertionError('exhausted reader repeated output')
  try:reader.main()
  except FileExistsError:pass
  else:raise AssertionError('reading plan overwritten')
  drivers.append(dict(mode=mode,path=root.relative_to(R).as_posix(),actual_production_worker_function=actual_worker,actual_parent_entity_final_reader_functions=True,synthetic_HTTPResponse_no_socket=True,synthetic_supervisor_and_guard_receipts=True,synthetic_parent_PID_injected_at_worker_OS_API=True,not_actual_network_process_integration=True,parser_executed=should_parse))
 finally:io.R,io.verify,io.owned,audit.R,retention.ROOT,transfer.ROOT,runner.build_opener,runner.os=saved
processes=[]
for name,command,timeout,rc,timed in [('success',[sys.executable,'-c','print("ok")'],10,0,False),('failure',[sys.executable,'-c','raise SystemExit(7)'],10,7,False),('timeout',[sys.executable,'-c','import time;time.sleep(30)'],.2,None,True)]:
 result=io.owned(command,O+'/'+name,timeout);io.write(O+'/'+name+'_supervisor.json',result);assert result['child_ended'] and result['timeout']==timed and (rc is None or result['returncode']==rc);processes.append(name)
try:io.owned([sys.executable,'-c','raise SystemExit(99)'],O+'/success',10)
except AssertionError:cases.append('exclusive-owned-output-prevents-launch')
else:raise AssertionError('owned launch overwrites output')
for path in R.glob('tools/*E803*.py'):ast.parse(path.read_text(encoding='utf8'),filename=str(path))
io.write('results/E803/v1/qualification_v2.json',dict(utc=io.now(),status='PASS',source_free=True,no_network=True,cases=cases,case_count=len(cases),synthetic_function_pipeline_drivers=drivers,actual_owned_process_cases=processes,full_2MiB_worker_cap_exercised=True,separate_negative_final_branches_executed=True,finite_controls_not_historical_or_wire_or_complete_integration_proof=True))
print(json.dumps(dict(status='PASS',cases=len(cases),synthetic_function_drivers=len(drivers),actual_owned_process_cases=len(processes))))
