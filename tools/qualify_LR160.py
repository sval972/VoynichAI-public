from pathlib import Path
from io import BytesIO,StringIO
from http.client import HTTPResponse
import sys,os,json,copy,time,unittest,importlib.util
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import LR160_io as io,LR160_contract as p,LR160_reference as q,LR160_reader as reader
from tools.run_LR160 import pipeline
from tools.LR160_verify import check
from src.corpus.http_entity_retention import retain_http_entity
OUT=io.BASE+'/qualification';io.local(OUT).mkdir(parents=True,exist_ok=False);cases=[]
def pdf(name='SYNTHETIC.pdf'):
 return dict(name=name,source='original',format='Text PDF',size='12345',md5='a'*32,sha1='b'*40)
def fixture():return dict(metadata={'identifier':p.ID,'title':'SYNTHETIC metadata only'},files=[pdf()],files_count=1)
def receipt():return dict(status=200,url=p.URLS[0],resolved_url=p.URLS[0],content_type='application/json',content_encoding='identity',error=None,stream=dict(complete=True,eof_seen=True,termination='eof',exception=None,declared_length_matches=True))
def same(label,r,b,good):
 a=p.analyze(r,b,0);z=q.analyze(r,b,0);assert a==z and a['ready']==good,(label,a,z);cases.append(label);return a

same('positive',receipt(),json.dumps(fixture()).encode(),True)
def test(label,v,selected=True,ready=True):
 a=same(label,receipt(),json.dumps(v).encode(),ready)
 if ready:assert (a['projection']['selected_original_PDF']is not None)==selected
 return a
for key,val in [('files',[]),('files',[False]),('files',[{'name':None}]),('files',[pdf(),pdf()]),('files_count',True),('files_count','1'),('files_count',2)]:
 v=fixture();v[key]=val;test('schema-'+key+str(len(cases)),v,False,False)
v=fixture();v['metadata']['identifier']='OTHER';test('wrong-item',v,False,False)
v=fixture();del v['files_count'];test('filecount-absent',v)
for name in ['../SYNTHETIC.pdf','/SYNTHETIC.pdf','a/b.pdf','a\\b.pdf','é.pdf','a'*157+'.pdf','.hidden.pdf','']:
 v=fixture();v['files'][0]['name']=name;test('unsafe-candidate-'+str(len(cases)),v,False)
for name in ['SYNTHETIC.PDF','a'*156+'.pdf']:
 v=fixture();v['files'][0]['name']=name;test('valid-candidate-name-'+str(len(cases)),v)
for key,val in [('source','derivative'),('source',True),('format','PDF'),('md5','A'*32),('md5',None),('sha1','A'*40),('sha1','b'*39),('sha1',None)]:
 v=fixture();v['files'][0][key]=val;test('descriptor-'+key+str(len(cases)),v,False)
for amount,valid in [(1,True),(268435456,True),(268435457,False),(True,False),(1.0,False),(0,False),(-1,False),('123',True),('000123',True),('268435456',True),('268435457',False),('0',False),('+1',False),(' 1',False),('١',False),('0'*5000+'1',True),('9'*5000,False)]:
 v=fixture();v['files'][0]['size']=amount;test('size-'+str(len(cases)),v,valid)
for key,val,atroot in [('is_dark',True,True),('access-restricted-item',True,False),('access-restricted-item','true',False)]:
 v=fixture();(v if atroot else v['metadata'])[key]=val;test('restriction-'+str(len(cases)),v,False)
v=fixture();v['metadata']['access-restricted-item']='UNKNOWN_SOURCE_VALUE';a=test('restriction-unknown-not-clearance',v);assert a['projection']['restrictions_absent_or_other_not_clearance']
v=fixture();v['files']=[{**pdf('derivative.pdf'),'source':'derivative'},pdf('z_first.pdf'),pdf('a_later.pdf')];v['files_count']=3;a=test('first-returned-eligible-no-derivative-fallback',v);assert a['projection']['selected_original_PDF']['name']=='z_first.pdf' and len(a['projection']['PDF_descriptors'])==3
v=fixture();v['files']=[pdf(str(i)+'.pdf') for i in range(16)];v['files_count']=16;test('PDF16',v)
v['files'].append(pdf('16.pdf'));v['files_count']=17;test('PDF17-refused-not-truncated',v,False,False)
v=fixture();v['files'] += [dict(name=str(i)+'_scandata.xml',format='Scandata') for i in range(16)];v['files_count']=17;a=test('scandata16',v);assert len(a['projection']['scandata_descriptors'])==16
v['files'].append(dict(name='16_scandata.xml',format='Scandata'));v['files_count']=18;test('scandata17-refused',v,False,False)
v=fixture();v['metadata']['description']='x'*5000;v['metadata']['volume']=None;a=test('bounded-missing-vs-null-fields',v);assert a['projection']['metadata']['description']=='UNKNOWN_RAW_PRESERVED_FIELD_LIMIT' and a['projection']['metadata']['volume']is None and a['projection']['metadata']['date']=='UNKNOWN_MISSING_FIELD'
for key,value in [('status',True),('status',403),('resolved_url',p.URLS[0]+'/'),('content_type','text/html'),('content_encoding','gzip'),('error','TLS')]:
 r=receipt();r[key]=value;same('HTTP-'+key+str(len(cases)),r,b'{}',False)
for key,value in [('complete',1),('eof_seen',False),('termination','byte_cap'),('exception',{}),('declared_length_matches',1)]:
 r=receipt();r['stream'][key]=value;same('stream-'+key,r,b'{}',False)
for b in [b'{',b'{"x":1,"x":2}',b'{"x":NaN}',b'{"x":1e9999}',b'\xef\xbb\xbf{}',b'\xff',b'{"x":"\\ud800"}',b'CAPTCHA',b'x'*(p.CAP+1)]:same('badJSON-'+str(len(cases)),receipt(),b,False)
goodplan=dict(URLs=p.URLS,max_GETs=1,per_entity_cap=p.CAP,total_entity_cap=p.CAP,no_redirect_retry_or_substitution=True,single_metadata_request_only=True);assert p.plan(goodplan)
for k,v in [('max_GETs',True),('URLs',[]),('total_entity_cap',1),('no_redirect_retry_or_substitution',False),('single_metadata_request_only',False)]:
 try:p.plan({**goodplan,k:v})
 except ValueError:cases.append('plan-'+k)
 else:raise AssertionError(k)
spec=importlib.util.spec_from_file_location('LR160_HTTP_fixture_module',R/'tests/test_http_entity_retention.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);module.ROOT=io.local(OUT+'/http_fixture_root');stream=StringIO();suite=unittest.defaultTestLoader.loadTestsFromModule(module);tests=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);io.local(OUT+'/HTTP_framing_tests.txt').open('x',encoding='utf8').write(stream.getvalue());assert tests.wasSuccessful()
class Socket:
 def __init__(self,b):self.b=b
 def makefile(self,mode):return BytesIO(self.b)
def fake(command,stem,timeout,mode):
 i=int(command[4]);out,raw=command[5:7];t=io.now();io.write(stem+'_launch.json',dict(utc=t,child_pid=os.getpid(),parent_pid=os.getpid(),command=command,timeout_seconds=timeout,SYNTHETIC=True));io.write(out+'/network_00_start.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getpid(),index=0,url=p.URLS[0],request_attempts=1,SYNTHETIC=True));v=fixture();status=200
 if mode=='refusal':status=403;v={'message':'constructed refusal'}
 if mode=='wrongid':v['metadata']['identifier']='OTHER'
 body=json.dumps(v).encode();response=HTTPResponse(Socket(('HTTP/1.1 '+str(status)+' SYNTHETIC\r\nContent-Type: application/json\r\nContent-Length: '+str(len(body))+'\r\n\r\n').encode()+body));response.begin();r=dict(utc=io.now(),index=0,url=p.URLS[0],resolved_url=p.URLS[0],method='GET',request_attempts=1,headers_sent=p.HEADERS,redirects_followed=0,credentials_or_cookies=False,proxy_handler='EMPTY_DIRECT_NO_PROXY',error=None,status=status,content_type='application/json',content_encoding='identity',body_path=raw+'/00_entity.bin',SYNTHETIC=True)
 with response:r['stream']=retain_http_entity(response,io.local(r['body_path']),byte_cap=p.CAP,expected_length=len(body))
 r.update(bytes=len(body),sha256=io.sha(r['body_path']),finished_utc=io.now());io.write(out+'/receipt_00.json',r);result=dict(utc=io.now(),child_pid=os.getpid(),parent_pid=os.getpid(),command=command,returncode=0,timeout=False,child_ended=True,SYNTHETIC=True)
 for key,b in [('stdout',b'SYNTHETIC_NETWORK\n'),('stderr',b'')]:
  path=stem+'_'+key+'.bin';io.local(path).open('xb').write(b);result[key]=b.decode();result[key+'_UTF8_valid']=True;result[key+'_raw']=dict(path=path,bytes=len(b),sha256=io.sha(path))
 return result
stages=[]
for mode in ['good','refusal','wrongid','missing','failed','deadline','corrupt']:
 root=OUT+'/stage_'+mode;io.local(root).mkdir()
 def owner(command,stem,timeout):
  if command[3]=='tools/LR160_request.py':return fake(command,stem,timeout,mode)
  if mode=='failed':
   x=io.owned([io.WORKER,'-X','utf8','-c','raise SystemExit(7)'],stem,timeout);l=io.read(stem+'_launch.json');io.local(stem+'_launch.json').rename(io.local(stem+'_original_launch.json'));l['command']=command;l['SYNTHETIC']=True;io.write(stem+'_launch.json',l);return {**x,'command':command}
  x=io.owned(command,stem,timeout)
  if mode=='missing':io.local(root+'/run/entity_00_audit.json').rename(io.local(root+'/preserved_missing_audit.json'))
  return x
 ticks=iter([0,181,181]) if mode=='deadline' else None;complete=pipeline(root+'/run',root+'/raw',owner,clock=(lambda:next(ticks)) if ticks else time.monotonic)
 if mode=='corrupt':
  path=root+'/run/analysis_00.json';v=io.read(path);io.local(path).rename(io.local(root+'/original_analysis.json'));v['value']['projection']['foreign_model_revision']='b'*40;io.write(path,v)
  try:check(root+'/run',root+'/raw')
  except AssertionError:stages.append(dict(mode=mode,corruption_rejected=True))
  else:raise AssertionError(mode)
 else:
  result=check(root+'/run',root+'/raw');assert (result['P0']=='PASS_SCOPED_PROVENANCE')==complete;stages.append(dict(mode=mode,P0=result['P0'],requests=result['actual_request_starts']))
controls=[]
for label,code,timeout in [('success','print(1)',5),('failure','raise SystemExit(7)',5),('timeout','import time;time.sleep(5)',0.1)]:
 x=io.owned([io.WORKER,'-X','utf8','-c',code],OUT+'/process_'+label,timeout);io.write(OUT+'/process_'+label+'_terminal.json',x);assert x['child_ended'] and x['timeout']==(label=='timeout') and (x['returncode']==0)==(label=='success');controls.append(dict(mode=label,returncode=x['returncode'],timeout=x['timeout'],child_ended=True))
readers=[]
for label in ['COMPLETE','PARTIAL','TRUNCATED','BAD_UTF8','BAD_SCALAR']:
 base=OUT+'/reading_'+label;io.local(base).mkdir();io.write(base+'/intent_00.json',dict(utc=io.now(),SYNTHETIC=True));path=base+'/input.json'
 if label=='BAD_UTF8':io.local(path).write_bytes(b'\xff')
 elif label=='BAD_SCALAR':io.local(path).write_bytes(b'{"status":"COMPLETE","note":"\\ud800"}')
 else:
  with io.local(path).open('x',encoding='utf8') as f:json.dump(dict(status=label,note='Synthetic العربية 🙂 byte path.'),f,ensure_ascii=False)
 x=io.owned([io.WORKER,'-X','utf8','tools/record_LR160_reading.py',base,path],base+'/child',10);io.write(base+'/terminal.json',x);assert x['child_ended'] and (x['returncode']==0)==(label not in ['BAD_UTF8','BAD_SCALAR']);readers.append(dict(mode=label,returncode=x['returncode'],child_ended=True))
a=dict(P0='SYNTHETIC',P1='SYNTHETIC',P2='SYNTHETIC',P3='NO_MODEL',actual_request_starts=1,entity_bytes=1,analyses=[p.inspect(fixture(),0)]);assert reader.text(a).isascii()
a['analyses'][0]['projection']['SYNTHETIC_BOUND_FIELD']={'SYNTHETIC':'x'*20000}
try:reader.text(a)
except ValueError:cases.append('projection-bound-reject')
else:raise AssertionError('cap')
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,cases=cases,case_count=len(cases),unchanged_HTTPResponse_framing_tests=tests.testsRun,actual_staged_driver_cases=stages,synthetic_network_receipts_not_real_requests=True,real_owned_process_controls=controls,actual_reader_cases=readers,negative_final_branches_qualified=True,real_network_requests=0));print(json.dumps(dict(status='PASS',checks=len(cases),stages=len(stages),HTTPtests=tests.testsRun)))
