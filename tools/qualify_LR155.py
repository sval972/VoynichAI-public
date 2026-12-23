from pathlib import Path
from io import BytesIO,StringIO
from http.client import HTTPResponse
import sys,os,json,copy,hashlib,base64,time,unittest,importlib.util
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import LR155_io as io,LR155_contract as p,LR155_reference as q,LR155_reader as reader
from tools.run_LR155 import pipeline
from tools.LR155_verify import check
from src.corpus.http_entity_retention import retain_http_entity
OUT=io.BASE+'/qualification';io.local(OUT).mkdir(parents=True,exist_ok=False);cases=[]

def fixture(i,body=b'SYNTHETIC documentation only\n'):
 n='README.md' if i==0 else 'LICENSE';oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
 return dict(name=n,path=n,type='file',size=len(body),sha=oid,encoding='base64',content=base64.b64encode(body).decode(),html_url='https://github.com/Imageomics/bioclip/blob/'+p.PIN+'/'+n,git_url='https://api.github.com/repos/Imageomics/bioclip/git/blobs/'+oid)
def receipt(i):return dict(status=200,url=p.URLS[i],resolved_url=p.URLS[i],content_type='application/json',content_encoding='identity',error=None,stream=dict(complete=True,eof_seen=True,termination='eof',exception=None,declared_length_matches=True))
def compare(label,v,i,good):
 b=json.dumps(v).encode();a,body=p.analyze(receipt(i),b,i)
 try:meta,ref=q.check_blob(b,i,OUT+'/case_'+str(len(cases)));ok=True
 except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):ok=False;meta=None;ref=None
 assert a['ready']==ok==good,(label,a,ok)
 if good:assert a['projection']==meta and body==ref
 cases.append(label)
for i in [0,1]:
 for b in [b'',b'hello\n', 'Synthetic العربية 🙂\r\n'.encode(),b'x'*65536]:compare('positive-'+str(len(cases)),fixture(i,b),i,True)
for key,value in [('name','../README.md'),('name','README.md/child'),('name','README.md.exe'),('name','r\u00e9adme'),('path','nested/README.md'),('type','symlink'),('encoding','none'),('size',True),('size',65537),('size',1),('sha','A'*40),('html_url','https://example.invalid'),('git_url','https://example.invalid'),('content','%%'),('content',None)]:
 v=fixture(0);v[key]=value;compare('reject-'+key+str(len(cases)),v,0,False)
v=fixture(0);v['sha']='a'*40;v['git_url']='https://api.github.com/repos/Imageomics/bioclip/git/blobs/'+'a'*40;compare('bad-blob-digest',v,0,False)
v=fixture(0);v['content']=v['content'][:5]+' \t'+v['content'][5:];compare('base64-space-not-repaired',v,0,False)
v=fixture(0);v['content']=v['content'][:4]+'\r\n'+v['content'][4:];compare('CRLF-only-permitted',v,0,True)
for b in [b'\xff',b'\xed\xa0\x80']:compare('badUTF8-'+str(len(cases)),fixture(0,b),0,False)
for key,value in [('status',True),('status',403),('resolved_url',p.URLS[0]+'/'),('content_type','text/html'),('content_encoding','gzip'),('error','TLS')]:
 r=receipt(0);r[key]=value;assert not p.entity_ready(r,b'{}',0) and not q.entity_ready(r,b'{}',0);cases.append('HTTP-'+key)
for key,value in [('complete',1),('eof_seen',False),('termination','byte_cap'),('exception',{}),('declared_length_matches',1)]:
 r=receipt(0);r['stream'][key]=value;assert not p.entity_ready(r,b'{}',0) and not q.entity_ready(r,b'{}',0);cases.append('stream-'+key)
for b in [b'{',b'{"x":1,"x":2}',b'{"x":NaN}',b'\xef\xbb\xbf{}',b'\xff',b'x'*(p.CAP+1)]:
 a,_=p.analyze(receipt(0),b,0);assert not a['ready'];cases.append('badJSON-'+str(len(cases)))
spec=importlib.util.spec_from_file_location('LR155_HTTP_fixture_module',R/'tests/test_http_entity_retention.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);module.ROOT=io.local(OUT+'/http_fixture_root');stream=StringIO();suite=unittest.defaultTestLoader.loadTestsFromModule(module);tests=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);io.local(OUT+'/HTTP_framing_tests.txt').open('x',encoding='utf8').write(stream.getvalue());assert tests.wasSuccessful()
class Socket:
 def __init__(self,b):self.b=b
 def makefile(self,mode):return BytesIO(self.b)
def fake(command,stem,timeout,mode):
 i=int(command[4]);out,raw=command[5:7];t=io.now();io.write(stem+'_launch.json',dict(utc=t,child_pid=os.getpid(),parent_pid=os.getpid(),command=command,timeout_seconds=timeout,SYNTHETIC=True));io.write(out+f'/network_{i:02}_start.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getpid(),index=i,url=p.URLS[i],request_attempts=1,SYNTHETIC=True));v=fixture(i);status=200
 if mode=='refusal' and i==0:status=403;v={'message':'constructed refusal'}
 if mode=='wrongfile' and i==0:v['name']='OTHER';v['path']='OTHER'
 if mode=='badhash' and i==0:v['sha']='a'*40;v['git_url']='https://api.github.com/repos/Imageomics/bioclip/git/blobs/'+'a'*40
 if mode=='second_refusal' and i==1:status=403;v={'message':'constructed refusal'}
 body=json.dumps(v).encode();response=HTTPResponse(Socket(('HTTP/1.1 '+str(status)+' SYNTHETIC\r\nContent-Type: application/json\r\nContent-Length: '+str(len(body))+'\r\n\r\n').encode()+body));response.begin();r=dict(utc=io.now(),index=i,url=p.URLS[i],resolved_url=p.URLS[i],method='GET',request_attempts=1,headers_sent=p.HEADERS,redirects_followed=0,credentials_or_cookies=False,proxy_handler='EMPTY_DIRECT_NO_PROXY',error=None,status=status,content_type='application/json',content_encoding='identity',body_path=raw+f'/{i:02}_entity.bin',SYNTHETIC=True)
 with response:r['stream']=retain_http_entity(response,io.local(r['body_path']),byte_cap=p.CAP,expected_length=len(body))
 r.update(bytes=len(body),sha256=io.sha(r['body_path']),finished_utc=io.now());io.write(out+f'/receipt_{i:02}.json',r);result=dict(utc=io.now(),child_pid=os.getpid(),parent_pid=os.getpid(),command=command,returncode=0,timeout=False,child_ended=True,SYNTHETIC=True)
 for key,b in [('stdout',b'SYNTHETIC_NETWORK\n'),('stderr',b'')]:
  path=stem+'_'+key+'.bin';io.local(path).open('xb').write(b);result[key]=b.decode();result[key+'_UTF8_valid']=True;result[key+'_raw']=dict(path=path,bytes=len(b),sha256=io.sha(path))
 return result
stages=[]
for mode in ['good','refusal','wrongfile','badhash','second_refusal','missing','failed','deadline','corrupt']:
 root=OUT+'/stage_'+mode;io.local(root).mkdir()
 def owner(command,stem,timeout):
  if command[3]=='tools/LR155_request.py':return fake(command,stem,timeout,mode)
  if mode=='failed':
   x=io.owned([io.WORKER,'-X','utf8','-c','raise SystemExit(7)'],stem,timeout);l=io.read(stem+'_launch.json');io.local(stem+'_launch.json').rename(io.local(stem+'_original_launch.json'));l['command']=command;l['SYNTHETIC']=True;io.write(stem+'_launch.json',l);return {**x,'command':command}
  x=io.owned(command,stem,timeout)
  if mode=='missing' and 'entity' in command[3]:io.local(root+'/run/entity_00_audit.json').rename(io.local(root+'/preserved_missing_audit.json'))
  return x
 ticks=iter([0,301,301]) if mode=='deadline' else None;complete=pipeline(root+'/run',root+'/raw',owner,clock=(lambda:next(ticks)) if ticks else time.monotonic)
 if mode=='corrupt':
  path=root+'/run/analysis_01.json';v=io.read(path);io.local(path).rename(io.local(root+'/original_analysis.json'));v['value']['projection']['bytes']+=1;io.write(path,v)
  try:check(root+'/run',root+'/raw')
  except AssertionError:stages.append(dict(mode=mode,corruption_rejected=True))
  else:raise AssertionError(mode)
 else:
  result=check(root+'/run',root+'/raw');assert (result['P0']=='PASS_SCOPED_PROVENANCE')==complete
  if mode in ['refusal','wrongfile','badhash']:assert result['actual_request_starts']==1
  stages.append(dict(mode=mode,P0=result['P0'],requests=result['actual_request_starts']))
controls=[]
for label,code,timeout in [('success','print(1)',5),('failure','raise SystemExit(7)',5),('timeout','import time;time.sleep(5)',0.1)]:
 x=io.owned([io.WORKER,'-X','utf8','-c',code],OUT+'/process_'+label,timeout);io.write(OUT+'/process_'+label+'_terminal.json',x);assert x['child_ended'] and x['timeout']==(label=='timeout') and (x['returncode']==0)==(label=='success');controls.append(dict(mode=label,returncode=x['returncode'],timeout=x['timeout'],child_ended=True))
readers=[]
for label in ['COMPLETE','PARTIAL','TRUNCATED','BAD_UTF8','BAD_SCALAR']:
 base=OUT+'/reading_'+label;io.local(base).mkdir();io.write(base+'/intent.json',dict(utc=io.now(),SYNTHETIC=True));path=base+'/input.json'
 if label=='BAD_UTF8':io.local(path).write_bytes(b'\xff')
 elif label=='BAD_SCALAR':io.local(path).write_bytes(b'{"status":"COMPLETE","note":"\\ud800"}')
 else:
  with io.local(path).open('x',encoding='utf8') as f:json.dump(dict(status=label,note='Synthetic العربية 🙂 byte path.'),f,ensure_ascii=False)
 x=io.owned([io.WORKER,'-X','utf8','tools/record_LR155_reading.py',base,path],base+'/child',10);io.write(base+'/terminal.json',x);assert x['child_ended'] and (x['returncode']==0)==(label not in ['BAD_UTF8','BAD_SCALAR']);readers.append(dict(mode=label,returncode=x['returncode'],child_ended=True))
meta,_=p.unpack(json.dumps(fixture(0)).encode(),0);assert 'SYNTHETIC' in reader.text(b'SYNTHETIC',meta,0)
for b in [b'\x00',b'x'*32768,'\u202e'.encode()]:
 try:reader.text(b,meta,0)
 except ValueError:cases.append('display-reject-'+str(len(cases)))
 else:raise AssertionError('display cap/control')
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,cases=cases,case_count=len(cases),unchanged_HTTPResponse_framing_tests=tests.testsRun,actual_staged_driver_cases=stages,synthetic_network_receipts_not_real_requests=True,real_owned_process_controls=controls,actual_reader_cases=readers,negative_final_branches_qualified=True,real_network_requests=0));print(json.dumps(dict(status='PASS',checks=len(cases),stages=len(stages),HTTPtests=tests.testsRun)))
