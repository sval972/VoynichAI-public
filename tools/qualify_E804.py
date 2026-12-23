from pathlib import Path
from http.client import HTTPResponse
from urllib.error import URLError
from types import SimpleNamespace
import sys,os,json,io as bytesio,copy,hashlib,ast,contextlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E804_io as io,E804_contract as p,E804_reference as q
import tools.run_E804 as runner
import tools.audit_E804 as audit
import tools.read_E804_ledger as reader
import tools.view_E804_next as viewer
import src.corpus.http_entity_retention as retention
import src.corpus.retained_transfer as transfer
O='results/E804/v1/qualification';(R/O).mkdir(parents=True,exist_ok=False);cases=[]
def eq(name,a,b):assert a==b,(name,a,b);cases.append(name)
reg=io.read('data/metadata/E804_preregistration.json')
for i in [0,1]:eq('URL'+str(i),p.url(i),q.expected_url(i));assert p.url(i)==reg['plans'][i]['URL']
for i in [None,True,-1,2,'0']:
 for f in [p.url,q.expected_url]:
  try:f(i)
  except ValueError:pass
  else:raise AssertionError('unsafe slot accepted')
 cases.append('bad-index'+str(i))
for i in [0,1]:
 fixed=dict(index=i,identifier=p.IDS[i],url=p.url(i),method='GET',max_GETs=1,byte_cap=p.CAP,no_redirect=True)
 for v,good in [(fixed,True),({},False),({**fixed,'index':1-i},False),({**fixed,'identifier':p.IDS[1-i]},False),({**fixed,'url':p.url(i)+'/x'},False),({**fixed,'max_GETs':2},False)]:
  for f in [p.plan,q.plan]:
   try:f(v)
   except ValueError:assert not good
   else:assert good
  cases.append('plan'+str(len(cases)))
for present,v in [(False,None),(True,None),(True,True),(True,False),(True,' TRUE '),(True,'false'),(True,'0'),(True,0),(True,1),(True,[]),(True,{}),(True,['true'])]:eq('flag'+str(len(cases)),p.flag(v,present),q.flag(v,present))
def item(i):return dict(metadata=dict(identifier=p.IDS[i],title='The art of stenographie',creator='Willis, John',date='1602' if i==0 else '1638'),files=[dict(name='example.pdf',format='Text PDF',size='1234',md5='a'*32),dict(name='thumb.jpg',format='JPEG')])
for i in [0,1]:
 v=item(i);eq('metadata'+str(i),p.metadata(v,i),q.metadata(v,i));assert p.metadata(v,i)['P3']=='PDF_FILE_RECORDS_ONLY'
 for x in [None,{},dict(v,error=False),dict(v,success=False),dict(v,metadata={**v['metadata'],'identifier':p.IDS[1-i]}),dict(v,files=[None]),dict(v,files=[{}]*50001),dict(v,files=[]),dict(v,metadata={**v['metadata'],'creator':'Edmond Willis'}),dict(v,files=[dict(format='PDF',name=None,private='true')]),dict(v,is_dark=True,is_restricted='false',metadata={**v['metadata'],'access-restricted-item':' true ','rights':['source claim']})]:eq('schema'+str(len(cases)),p.metadata(x,i),q.metadata(x,i))
 for f in [dict(name='x.PDF'),dict(name='x.pdfx'),dict(format='Image Container PDF'),dict(format=7),dict(private='false',format='PDF')]:eq('file'+str(len(cases)),p.metadata(dict(v,files=[f]),i),q.metadata(dict(v,files=[f]),i))
 for raw in [b'{"a":1,"a":2}',b'NaN',b'{"x":1e309}',b'\xff',json.dumps(v).encode()]:eq('strictJSON'+str(len(cases)),p.analyze(raw,i),q.analyze(raw,i))
 r=dict(status=200,url=p.url(i),resolved_url=p.url(i),content_type='application/json',content_encoding='identity',error=None,stream=dict(complete=True,eof_seen=True,termination='eof',exception=None,automatic_retry=False,unclassified_error_fragments_appended_to_entity=False,declared_length_matches=True))
 for key,value in [('status',403),('resolved_url',p.url(1-i)),('content_type','text/html'),('content_encoding','gzip'),('error','x')]:
  d=copy.deepcopy(r);d[key]=value;eq('HTTP'+str(len(cases)),p.entity_ready(d,b'{}',i),q.entity_ready(d,b'{}',i));assert not p.entity_ready(d,b'{}',i)
 for raw in [b'{}',b'<html>x',b'ClientChallenge',b'Access Denied',b'x'*(p.CAP+1)]:eq('body'+str(len(cases)),p.entity_ready(r,raw,i),q.entity_ready(r,raw,i))
for n in [0,199992,199993]:eq('readerbound'+str(n),p.payload(dict(x='a'*n)),q.payload(dict(x='a'*n)))
class Sock:
 def __init__(self,b):self.b=b
 def makefile(self,*a,**k):return bytesio.BytesIO(self.b)
class FakeOpen:
 def __init__(self,mode):self.mode=mode
 def open(self,request,timeout):
  i=[p.url(n) for n in range(2)].index(request.full_url);assert request.method=='GET' and timeout==45
  if self.mode=='outer_error_first' and i==0:raise URLError('SYNTHETIC socket failure')
  v=item(i);body=json.dumps(v).encode();mime='application/json';status='200 OK'
  if self.mode=='wrong_ID_first' and i==0:body=json.dumps(item(1)).encode()
  elif self.mode=='bad_JSON_first' and i==0:body=b'{"a":1,"a":2}'
  elif self.mode=='private':v['is_restricted']=True;v['files'][0]['private']='true';body=json.dumps(v).encode()
  elif self.mode=='challenge_first' and i==0:body=b'ClientChallenge'
  elif self.mode=='html_first' and i==0:body=b'<html>x</html>';mime='text/html'
  elif self.mode=='cap_first' and i==0:body=b'x'*(p.CAP+1)
  elif self.mode=='denial_second' and i==1:status='403 Forbidden'
  length=len(body)+7 if self.mode=='length_mismatch_first' and i==0 else len(body)
  wire=('HTTP/1.1 '+status+'\r\nContent-Type: '+mime+'\r\nContent-Length: '+str(length)+'\r\n\r\n').encode()+body
  response=HTTPResponse(Sock(wire));response.begin();response.geturl=lambda:p.url(i);return response
saved=(io.R,io.verify,io.owned,audit.R,retention.ROOT,transfer.ROOT,runner.build_opener,runner.os,runner.time);drivers=[]
modes=['positive','private','wrong_ID_first','bad_JSON_first','challenge_first','html_first','cap_first','length_mismatch_first','outer_error_first','worker_failed_first','entity_checker_failed_first','denial_second','deadline_after_network']
for mode in modes:
 root=R/O/('source_free_'+mode)
 for folder in ['data/metadata','tools','logs/storage_resume_2026_10_03']:(root/folder).mkdir(parents=True)
 for name in ['run_E804.py','audit_E804.py']:(root/'tools'/name).write_bytes((R/'tools'/name).read_bytes())
 io.R=root;io.verify=lambda:None;audit.R=root;retention.ROOT=transfer.ROOT=root;runner.build_opener=lambda *a,**k:FakeOpen(mode);runner.os=SimpleNamespace(getpid=os.getpid,getppid=os.getpid)
 if mode=='deadline_after_network':
  ticks=iter([0,0,300,300]);runner.time=SimpleNamespace(monotonic=lambda:next(ticks))
 try:
  io.write('data/metadata/E804_preregistration.json',dict(bindings={},plans=[dict(URL=p.url(i)) for i in range(2)]))
  io.write('data/metadata/E804_code_freeze.json',dict(bindings={},runtime_files=[],qualification_guard_tag='E804_qualification_v1'))
  io.write('data/metadata/E804_network_permission.json',dict(sandbox_permissions='require_escalated',SYNTHETIC_NOT_AN_ACTUAL_PERMISSION_GRANT=True))
  calls=[]
  def synthetic_owned(command,stem,timeout):
   i=int(command[-1]);io.write(stem+'_launch.json',dict(utc=io.now(),child_pid=os.getpid(),parent_pid=os.getpid(),command=command,timeout_seconds=timeout,SYNTHETIC_PROCESS_RECEIPT=True));rc=0
   calls.append(dict(index=i,stage='worker' if stem.endswith('/network') else 'entity'))
   if stem.endswith('/network'):
    if mode=='worker_failed_first' and i==0:rc=7
    else:runner.worker(i)
   else:
    if mode=='entity_checker_failed_first' and i==0:rc=7
    else:audit.entity(i)
   out=dict(utc=io.now(),child_pid=os.getpid(),parent_pid=os.getpid(),command=command,returncode=rc,timeout=False,child_ended=True,SYNTHETIC_PROCESS_RECEIPT=True)
   for k in ['stdout','stderr']:
    path=stem+'_'+k+'.bin';io.local(path).write_bytes(b'');out[k]='';out[k+'_UTF8_valid']=True;out[k+'_raw']=dict(path=path,bytes=0,sha256=hashlib.sha256(b'').hexdigest())
   return out
  io.owned=synthetic_owned;capture=bytesio.StringIO()
  with contextlib.redirect_stdout(capture):runner.main()
  io.local('source_free_pipeline_stdout.txt').write_text(capture.getvalue(),encoding='utf8')
  for tag in ['E804_registration_v1','E804_qualification_v1','E804_freeze_v1','E804_pipeline_v1']:
   io.write('logs/storage_resume_2026_10_03/'+tag+'_guard.json',dict(worker_returncode=0,worker_pid=os.getpid(),stop_reason=None,storage_events=[],finished_utc=io.now(),SYNTHETIC_GUARD=True));(root/'logs/storage_resume_2026_10_03'/str(tag+'.log')).write_text('SYNTHETIC\n')
  audit.final();a=io.read('results/E804/v1/independent_audit.json');summary=io.read(io.BASE+'/summary.json')
  expected=2 if mode in ['positive','private','wrong_ID_first','bad_JSON_first','denial_second'] else 1
  assert len(a['requests'])==expected and len([c for c in calls if c['stage']=='worker'])==expected
  if mode=='entity_checker_failed_first':assert a['P0']=='PARTIAL_ENTITY_CHECKER_FAILED_OR_TIMEOUT'
  elif mode=='deadline_after_network':assert a['P0']=='PARTIAL_TOTAL_DEADLINE' and not (root/io.BASE/'slot_00/analysis.json').exists()
  else:assert a['P0']=='PASS_SCOPED_PROVENANCE'
  if mode=='private':assert all(r['analysis']['pdf_like_files'][0]['private_flag']['state']=='EXPLICIT_TRUE' and r['analysis']['item_flags']['is_restricted']['state']=='EXPLICIT_TRUE' for r in a['requests'])
  if mode=='wrong_ID_first':assert a['requests'][0]['analysis']['P2']=='NOT_READY' and a['requests'][1]['analysis']['P2']=='ITEM_METADATA_SCHEMA_ONLY'
  if mode=='cap_first':assert io.local(io.RAW+'/00_entity.bin').stat().st_size==p.CAP
  io.write('logs/storage_resume_2026_10_03/OP_E804_final_audit_v1_guard.json',dict(worker_returncode=0,stop_reason=None,storage_events=[],SYNTHETIC_GUARD=True))
  with contextlib.redirect_stdout(capture):reader.main()
  rp=io.read('results/E804/v1/catalogue_reading/plan.json');parts=[]
  for c in rp['chunks']:
   ss=bytesio.StringIO()
   with contextlib.redirect_stdout(ss):viewer.main()
   parts.append(ss.getvalue()[:-1])
  assert ''.join(parts)==q.payload(io.read(io.BASE+'/ledger.json'))[0]
  try:viewer.main()
  except RuntimeError:pass
  else:raise AssertionError('reader repeated output')
  try:reader.main()
  except FileExistsError:pass
  else:raise AssertionError('reading plan overwritten')
  drivers.append(dict(mode=mode,path=root.relative_to(R).as_posix(),actual_worker_entity_parent_final_reader_functions=True,synthetic_HTTP_and_process_guard_parent_PID_records=True,actual_calls=calls,expected_item_slots=expected,not_actual_network_process_integration=True))
 finally:io.R,io.verify,io.owned,audit.R,retention.ROOT,transfer.ROOT,runner.build_opener,runner.os,runner.time=saved
processes=[]
for name,command,timeout,rc,timed in [('success',[sys.executable,'-c','print("ok")'],10,0,False),('failure',[sys.executable,'-c','raise SystemExit(7)'],10,7,False),('timeout',[sys.executable,'-c','import time;time.sleep(30)'],.2,None,True)]:
 result=io.owned(command,O+'/'+name,timeout);io.write(O+'/'+name+'_supervisor.json',result);assert result['child_ended'] and result['timeout']==timed and (rc is None or result['returncode']==rc);processes.append(name)
for path in R.glob('tools/*E804*.py'):ast.parse(path.read_text(encoding='utf8'),filename=str(path))
io.write('results/E804/v1/qualification.json',dict(utc=io.now(),status='PASS',no_network=True,source_free=True,cases=cases,case_count=len(cases),synthetic_function_pipeline_drivers=drivers,actual_owned_process_cases=processes,full_2MiB_worker_cap_exercised=True,finite_controls_not_full_integration_or_historical_truth=True))
print(json.dumps(dict(status='PASS',cases=len(cases),synthetic_function_drivers=len(drivers),actual_owned_process_cases=len(processes))))
