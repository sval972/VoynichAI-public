from pathlib import Path
from io import BytesIO,StringIO
from http.client import HTTPResponse
import sys,os,json,copy,hashlib,time,unittest,importlib.util
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import LR154_io as io,LR154_contract as p,LR154_reference as q,LR154_reader as reader
from tools.run_LR154 import pipeline
from tools.LR154_verify import check
from tools.LR154_preflight import validate
from src.corpus.http_entity_retention import retain_http_entity
OUT=io.BASE+'/qualification';io.local(OUT).mkdir(parents=True,exist_ok=False);cases=[]
def repository():return dict(id=42,full_name='Imageomics/bioclip',html_url='https://github.com/Imageomics/bioclip',private=False,default_branch='SYNTHETIC_BRANCH',description='Synthetic العربية 🙂 metadata only',license=dict(spdx_id='UNKNOWN_SYNTHETIC'),unknown='raw-preserved')
def commit():return [dict(sha='a'*40,url='https://api.github.com/repos/Imageomics/bioclip/commits/'+'a'*40,html_url='https://github.com/Imageomics/bioclip/commit/'+'a'*40,commit=dict(message='NOT_PROJECTED',author=dict(email='NOT_PROJECTED')))]
def receipt(i):return dict(status=200,url=p.URLS[i],resolved_url=p.URLS[i],content_type='application/json',content_encoding='identity',error=None,stream=dict(complete=True,eof_seen=True,termination='eof',exception=None,declared_length_matches=True))
def same(label,r,b,i):
 a=p.analyze(r,b,i);z=q.analyze(r,b,i);assert a==z,(label,a,z);cases.append(label);return a
for i,v in [(0,repository()),(1,commit())]:assert same('positive-'+str(i),receipt(i),json.dumps(v).encode(),i)['ready']
for key,value in [('status',True),('status',403),('resolved_url',p.URLS[0]+'/'),('content_type','text/html'),('content_encoding','gzip'),('error','TLS')]:
 r=receipt(0);r[key]=value;assert not same('HTTP-reject-'+key,r,b'{}',0)['ready']
for key,value in [('complete',False),('complete',1),('eof_seen',1),('termination','byte_cap_unverified_end'),('exception',{'synthetic':True}),('declared_length_matches',False),('declared_length_matches',1)]:
 r=receipt(0);r['stream'][key]=value;assert not same('stream-reject-'+key+str(len(cases)),r,b'{}',0)['ready']
for b in [b'{',b'{"x":1,"x":2}',b'{"x":NaN}',b'{"x":1e9999}',b'\xef\xbb\xbf{}',b'\xff',b'{"x":"\\ud800"}',b'CAPTCHA',b'x'*(p.CAP+1)]:assert not same('badJSON-entity-'+str(len(cases)),receipt(0),b,0)['ready']
for key,value in [('id',True),('id',0),('full_name','OTHER/fixture'),('html_url','https://example.invalid'),('private',True),('private',0),('default_branch',''),('default_branch',None)]:
 v=repository();v[key]=value;assert not same('repo-reject-'+key+str(len(cases)),receipt(0),json.dumps(v).encode(),0)['ready']
for desc,license in [('x'*1025,False),({'unsupported':True},{'name':['badtype']}),(None,None)]:
 v=repository();v.update(description=desc,license=license);a=same('unknown-fields-'+str(len(cases)),receipt(0),json.dumps(v).encode(),0);assert a['ready'] and a['projection']['license_or_ability_verified'] is False
for value in [[],[commit()[0],commit()[0]],{},None]:assert not same('commit-list-reject-'+str(len(cases)),receipt(1),json.dumps(value).encode(),1)['ready']
for key,value in [('sha','A'*40),('sha','a'*39),('sha','a'*64),('sha',True),('url','https://example.invalid'),('html_url','https://example.invalid')]:
 v=commit();v[0][key]=value;assert not same('commit-reject-'+key+str(len(cases)),receipt(1),json.dumps(v).encode(),1)['ready']
plan=dict(URLs=p.URLS,max_GETs=2,per_entity_cap=p.CAP,total_entity_cap=2*p.CAP,no_redirect_retry_or_substitution=True,second_request_requires_first_identity=True);assert p.plan(plan);cases.append('exact-plan')
for key,value in [('max_GETs',True),('URLs',p.URLS[::-1]),('per_entity_cap',1),('no_redirect_retry_or_substitution',False)]:
 try:p.plan({**plan,key:value})
 except ValueError:cases.append('plan-reject-'+key)
 else:raise AssertionError(key)
# Run unchanged actual HTTPResponse framing tests with a new project-local fixture root.
spec=importlib.util.spec_from_file_location('LR154_HTTP_fixture_module',R/'tests/test_http_entity_retention.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);module.ROOT=io.local(OUT+'/http_fixture_root');stream=StringIO();suite=unittest.defaultTestLoader.loadTestsFromModule(module);testresult=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);io.local(OUT+'/HTTP_framing_tests.txt').open('x',encoding='utf8').write(stream.getvalue());assert testresult.wasSuccessful();cases.append('unchanged-HTTPResponse-framing-suite-'+str(testresult.testsRun))
class Socket:
 def __init__(self,b):self.b=b
 def makefile(self,mode):return BytesIO(self.b)
def fake_network(command,stem,timeout,mode):
 index=int(command[4]);out,raw=command[5:7];started=io.now();io.write(stem+'_launch.json',dict(utc=started,child_pid=os.getpid(),parent_pid=os.getpid(),command=command,timeout_seconds=timeout,SYNTHETIC=True));io.write(out+f'/network_{index:02}_start.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getpid(),index=index,url=p.URLS[index],request_attempts=1,SYNTHETIC=True));v=repository() if index==0 else commit();status=200
 if mode=='wrong_repository' and index==0:v['full_name']='OTHER/fixture'
 if (mode=='root_refusal' and index==0) or (mode=='commit_refusal' and index==1):v=dict(message='constructed refusal');status=403
 body=json.dumps(v,ensure_ascii=False).encode()
 if mode=='commit_malformed' and index==1:body=b'['
 wire=('HTTP/1.1 '+str(status)+' SYNTHETIC\r\nContent-Type: application/json\r\nContent-Length: '+str(len(body))+'\r\n\r\n').encode()+body;response=HTTPResponse(Socket(wire));response.begin();r=dict(utc=io.now(),index=index,url=p.URLS[index],resolved_url=p.URLS[index],method='GET',request_attempts=1,headers_sent=p.HEADERS,redirects_followed=0,credentials_or_cookies=False,proxy_handler='EMPTY_DIRECT_NO_PROXY',error=None,status=status,content_type='application/json',content_encoding='identity',body_path=raw+f'/{index:02}_entity.bin',SYNTHETIC=True)
 with response:r['stream']=retain_http_entity(response,io.local(r['body_path']),byte_cap=p.CAP,expected_length=len(body))
 r.update(bytes=len(body),sha256=io.sha(r['body_path']),finished_utc=io.now());io.write(out+f'/receipt_{index:02}.json',r);result=dict(utc=io.now(),child_pid=os.getpid(),parent_pid=os.getpid(),command=command,returncode=0,timeout=False,child_ended=True,SYNTHETIC=True)
 for key,b in [('stdout',b'SYNTHETIC_NETWORK_RESPONSE\n'),('stderr',b'')]:
  path=stem+'_'+key+'.bin';io.local(path).open('xb').write(b);result[key]=b.decode();result[key+'_UTF8_valid']=True;result[key+'_raw']=dict(path=path,bytes=len(b),sha256=io.sha(path))
 return result
stages=[]
for mode in ['good','root_refusal','wrong_repository','commit_refusal','commit_malformed','network_failed','entity_failed','missing_entity','deadline','analysis_corrupt']:
 root=OUT+'/stage_'+mode;io.local(root).mkdir()
 def owner(command,stem,timeout):
  isnet=command[3]=='tools/LR154_request.py';fail=(mode=='network_failed' and isnet) or (mode=='entity_failed' and not isnet)
  if fail:
   r=io.owned([io.WORKER,'-X','utf8','-c','raise SystemExit(7)'],stem,timeout);l=io.read(stem+'_launch.json');io.local(stem+'_launch.json').rename(io.local(stem+'_original_launch.json'));l['command']=command;l['SYNTHETIC']=True;io.write(stem+'_launch.json',l);return {**r,'command':command}
  if isnet:return fake_network(command,stem,timeout,mode)
  r=io.owned(command,stem,timeout)
  if mode=='missing_entity':io.local(root+'/run/entity_00_audit.json').rename(io.local(root+'/preserved_missing_entity_audit.json'))
  return r
 ticks=iter([0,241,241]) if mode=='deadline' else None;complete=pipeline(root+'/run',root+'/raw',owner=owner,clock=(lambda:next(ticks)) if ticks else time.monotonic)
 if mode=='analysis_corrupt':
  path=root+'/run/analysis_01.json';v=io.read(path);io.local(path).rename(io.local(root+'/preserved_original_analysis.json'));v['value']['ready']=False;io.write(path,v)
  try:check(root+'/run',root+'/raw')
  except AssertionError:stages.append(dict(mode=mode,corruption_rejected=True))
  else:raise AssertionError(mode)
 else:
  result=check(root+'/run',root+'/raw');assert (result['P0']=='PASS_SCOPED_PROVENANCE')==complete
  if mode in ['root_refusal','wrong_repository']:assert result['actual_request_starts']==1 and result['P1']=='NOT_READY'
  stages.append(dict(mode=mode,P0=result['P0'],requests=result['actual_request_starts']))
controls=[]
for label,code,timeout in [('success','print(1)',5),('failure','raise SystemExit(7)',5),('timeout','import time;time.sleep(5)',0.1)]:
 x=io.owned([io.WORKER,'-X','utf8','-c',code],OUT+'/process_'+label,timeout);io.write(OUT+'/process_'+label+'_terminal.json',x);assert x['child_ended'] and x['timeout']==(label=='timeout') and (x['returncode']==0)==(label=='success');controls.append(dict(mode=label,returncode=x['returncode'],timeout=x['timeout'],child_ended=True))
readers=[]
for label in ['COMPLETE','PARTIAL','TRUNCATED','BAD_UTF8','BAD_SCALAR']:
 base=OUT+'/reading_'+label;io.local(base).mkdir();io.write(base+'/intent_00.json',dict(utc=io.now(),SYNTHETIC=True));path=base+'/input.json'
 if label=='BAD_UTF8':io.local(path).write_bytes(b'\xff')
 elif label=='BAD_SCALAR':io.local(path).write_bytes(b'{"status":"COMPLETE","note":"\\ud800"}')
 else:
  with io.local(path).open('x',encoding='utf8') as f:json.dump(dict(status=label,note='Synthetic العربية 🙂 literal receipt.'),f,ensure_ascii=False)
 x=io.owned([io.WORKER,'-X','utf8','tools/record_LR154_reading.py',base,path],base+'/child',10);io.write(base+'/terminal.json',x);assert x['child_ended'] and (x['returncode']==0)==(label not in ['BAD_UTF8','BAD_SCALAR']);readers.append(dict(mode=label,returncode=x['returncode'],child_ended=True))
fake=dict(P0='SYNTHETIC',P1='SYNTHETIC',P2='SYNTHETIC',P3='NO_MODEL',actual_request_starts=2,entity_bytes=1,analyses=[dict(projection=p.inspect(repository(),0)['projection'])]);assert reader.text(fake).isascii();cases.append('bounded-ASCII-projection')
bad=copy.deepcopy(fake);bad['analyses'][0]['projection']['description']='x'*10000
try:reader.text(bad)
except ValueError:cases.append('oversized-projection-refused')
else:raise AssertionError('readingcap')
a=dict(script='tools/register_LR154.py',worker_returncode=0,stop_reason=None,storage_events=[],started_utc='2000-01-01T00:00:00+00:00',finished_utc='2000-01-01T00:00:02+00:00');b={**a,'script':'tools/qualify_LR154.py','started_utc':'2000-01-01T00:00:03+00:00','finished_utc':'2000-01-01T00:00:04+00:00'};reg=dict(utc='2000-01-01T00:00:01+00:00');assert validate(reg,a,b);cases.append('prospective-guard-positive')
for key,v in [('script','BAD'),('worker_returncode',True),('worker_returncode',1),('storage_events',[154]),('stop_reason','DISK'),('started_utc','2000-01-01T00:00:03+00:00'),('started_utc','2000-01-01T00:00:00')]:
 try:validate(reg,{**a,key:v},b)
 except (AssertionError,TypeError,ValueError):cases.append('guard-reject-'+str(len(cases)))
 else:raise AssertionError('guard')
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,unchanged_HTTPResponse_framing_tests=testresult.testsRun,actual_staged_driver_cases=stages,synthetic_network_receipts_not_real_requests=True,real_owned_process_controls=controls,actual_reader_cases=readers,negative_final_branches_qualified=True,real_network_requests=0));print(json.dumps(dict(status='PASS',checks=len(cases),HTTPtests=testresult.testsRun,stages=len(stages),readers=len(readers))))
