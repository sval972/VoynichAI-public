from pathlib import Path
from io import BytesIO
from http.client import HTTPResponse
import sys,json,os,hashlib,copy,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E865_io as io,E865_contract as p,E865_reference as q,E865_reader as reader
from tools.E865_item import item as pipeline
from tools.E865_item_verify import check_item as check
from tools.E865_release_gate_contract import validate as gate
from src.corpus.http_entity_retention import retain_http_entity
OUT=io.BASE+'/qualification';io.local(OUT).mkdir(parents=True);cases=[]
def receipt():return dict(url=p.URL,resolved_url=p.URL,status=200,content_type='application/octet-stream',content_encoding='identity',error=None,stream=dict(complete=True,eof_seen=True,termination='eof',exception=None,declared_length_matches=True))
body=b'PK\x03\x04SYNTHETIC_OPAQUE_BINARY';asset={**p.ASSET,'expected_size':len(body),'expected_SHA256':hashlib.sha256(body).hexdigest()}
def same(label,r,b,a=asset,want=True):
 v=p.precheck(r,b,a);assert v==q.precheck(r,b,a) and v['eligible_for_native']==want;cases.append(label);return v
same('positive-precheck',receipt(),body)
for key,val in [('status',True),('status',403),('content_type','text/html'),('content_encoding','gzip'),('resolved_url',p.URL+'/'),('error','TLS')]:
 r=receipt();r[key]=val;same('refuse-'+key,r,body,want=False)
for key,val in [('complete',1),('eof_seen',False),('termination','byte_cap'),('exception',{}),('declared_length_matches',1)]:
 r=receipt();r['stream'][key]=val;same('stream-refuse-'+key,r,body,want=False)
for b in [b'',body[:-1],b'NOTZIP'+body[6:],b'x'*(p.CAP+1)]:same('byte-refusal-'+str(len(cases)),receipt(),b,want=False)
digest=hashlib.sha256(body).hexdigest()
for raw in [digest.encode(),b'header\r\n'+digest.upper().encode()+b'\r\nmessage\r\n',b'\t '+digest.encode()+b' \t\r\n']:
 assert p.parse_native(raw)==q.parse_native(raw)==digest;cases.append('native-hex-positive-'+str(len(cases)))
for raw in [b'',digest[:-1].encode(),digest.encode()+b'\n'+digest.encode(),b'prefix '+digest.encode(),digest.encode()+b' suffix',b'g'*64]:
 for f in [p.parse_native,q.parse_native]:
  try:f(raw)
  except ValueError:pass
  else:raise AssertionError('hex refusal')
 cases.append('native-hex-refusal-'+str(len(cases)))
positive_native=[]
for size in [5,4096,1497056]:
 b=b'PK\x03\x04'+bytes([size%251])*(size-4);path=OUT+'/native_fixture_'+str(size)+'.bin';io.local(path).open('xb').write(b);s=io.owned([p.CERTUTIL,'-hashfile',str(io.local(path)),'SHA256'],OUT+'/native_fixture_'+str(size),10);io.write(OUT+'/native_fixture_'+str(size)+'_terminal.json',s);assert s['returncode']==0 and not s['timeout'] and s['child_ended'];h=hashlib.sha256(b).hexdigest();assert p.parse_native(io.local(s['stdout_raw']['path']).read_bytes())==q.parse_native(io.local(s['stdout_raw']['path']).read_bytes())==h;positive_native.append(dict(bytes=size,SHA256=h));cases.append('actual-native-Python-'+str(size))
class Socket:
 def __init__(self,b):self.b=b
 def makefile(self,mode):return BytesIO(self.b)
def fake(cmd,stem,timeout,b,mode):
 out,raw=cmd[4:6];io.write(stem+'_launch.json',dict(utc=io.now(),child_pid=os.getpid(),parent_pid=os.getpid(),command=cmd,timeout_seconds=timeout,SYNTHETIC=True));io.write(out+'/network_00_start.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getpid(),index=0,url=p.URL,request_attempts=1,SYNTHETIC=True));status=403 if mode=='refusal' else 200;response=HTTPResponse(Socket(('HTTP/1.1 '+str(status)+' SYNTHETIC\r\nContent-Type: application/octet-stream\r\nContent-Length: '+str(len(b))+'\r\n\r\n').encode()+b));response.begin();r=dict(utc=io.now(),index=0,url=p.URL,resolved_url=p.URL,method='GET',request_attempts=1,headers_sent=p.HEADERS,redirects_followed=0,credentials_or_cookies=False,proxy_handler='EMPTY_DIRECT_NO_PROXY',error=None,status=status,content_type='application/octet-stream',content_encoding='identity',body_path=raw+'/00_entity.bin',SYNTHETIC=True)
 with response:r['stream']=retain_http_entity(response,io.local(r['body_path']),byte_cap=p.CAP,expected_length=len(b))
 r.update(bytes=len(b),sha256=io.sha(r['body_path']),finished_utc=io.now());io.write(out+'/receipt_00.json',r);s=dict(utc=io.now(),child_pid=os.getpid(),parent_pid=os.getpid(),command=cmd,returncode=0,timeout=False,child_ended=True,SYNTHETIC=True)
 for key,b in [('stdout',b'SYNTHETIC_NETWORK\n'),('stderr',b'')]:
  path=stem+'_'+key+'.bin';io.local(path).open('xb').write(b);s[key]=b.decode();s[key+'_UTF8_valid']=True;s[key+'_raw']=dict(path=path,bytes=len(b),sha256=io.sha(path))
 return s
stages=[]
for mode in ['good','refusal','zero_size','wrong_signature','wrong_expected_hash','native_failed','native_timeout','deadline','corrupt_native_receipt','missing_edition']:
 root=OUT+'/stage_'+mode;io.local(root).mkdir();data=b'' if mode=='zero_size' else (b'BAD!'+body[4:] if mode=='wrong_signature' else body);profile={**asset,'expected_SHA256':'b'*64} if mode=='wrong_expected_hash' else asset
 def owner(cmd,stem,timeout):
  if cmd[0]==io.WORKER:return fake(cmd,stem,timeout,data,mode)
  if mode=='native_failed':io.local(root+'/raw/00_entity.bin').rename(io.local(root+'/preserved_native_missing_input.bin'))
  s=io.owned(cmd,stem,.000001 if mode=='native_timeout' else timeout)
  if mode=='native_failed':io.local(root+'/preserved_native_missing_input.bin').rename(io.local(root+'/raw/00_entity.bin'))
  return s
 ticks=iter([0,121,122]) if mode=='deadline' else None;complete=pipeline(root+'/run',root+'/raw',profile,owner=owner,clock=(lambda:next(ticks)) if ticks else time.monotonic)
 if mode in ['corrupt_native_receipt','missing_edition']:
  if mode=='corrupt_native_receipt':
   path=root+'/run/native_SHA256_stdout.bin';io.local(path).rename(io.local(root+'/preserved_native_stdout.bin'));io.local(path).open('xb').write(b'CORRUPT')
  else:io.local(root+'/raw/'+p.NAME).rename(io.local(root+'/preserved_missing_edition.whl'))
  try:check(root+'/run',root+'/raw')
  except (AssertionError,FileNotFoundError):stages.append(dict(mode=mode,corruption_or_missing_rejected=True))
  else:raise AssertionError(mode)
 else:
  a=check(root+'/run',root+'/raw');assert (a['P0']=='PASS_SCOPED_PROVENANCE')==complete and (a['P1']=='VERIFIED_EXACT_WHEEL_BYTES')==(mode=='good');stages.append(dict(mode=mode,P0=a['P0'],P1=a['P1'],native_children=a['native_hash_children_started']))
  if mode in ['refusal','zero_size','wrong_signature']:assert a['native_hash_children_started']==0
# Real network worker must fail before any network-start intent on synthetic paths.
s=io.owned([io.WORKER,'-X','utf8','tools/E865_request.py',OUT+'/forbidden_network',OUT+'/forbidden_raw'],OUT+'/real_worker_refusal',10);io.write(OUT+'/real_worker_refusal_terminal.json',s);assert s['returncode']!=0 and s['child_ended'] and not io.local(OUT+'/forbidden_network/network_00_start.json').exists();cases.append('real-network-worker-refuses-synthetic-paths')
controls=[]
for label,code,timeout in [('success','print(1)',5),('failure','raise SystemExit(7)',5),('timeout','import time;time.sleep(5)',.1)]:
 s=io.owned([io.WORKER,'-X','utf8','-c',code],OUT+'/process_'+label,timeout);io.write(OUT+'/process_'+label+'_terminal.json',s);assert s['child_ended'] and s['timeout']==(label=='timeout') and (s['returncode']==0)==(label=='success');controls.append(label)
readers=[]
for label in ['COMPLETE','PARTIAL','TRUNCATED','BAD_UTF8','BAD_SCALAR']:
 base=OUT+'/nested/reading_'+label;io.local(base).mkdir(parents=True);io.write(base+'/intent.json',dict(utc=io.now(),SYNTHETIC=True));path=base+'/input.json'
 if label=='BAD_UTF8':io.local(path).write_bytes(b'\xff')
 elif label=='BAD_SCALAR':io.local(path).write_bytes(b'{"status":"COMPLETE","note":"\\ud800"}')
 else:io.local(path).write_bytes(json.dumps(dict(status=label,note='SYNTHETIC العربية 🙂 strictbytepath.'),ensure_ascii=False).encode())
 s=io.owned([io.WORKER,'-X','utf8','tools/record_E865_reading.py',base,path],base+'/child',10);io.write(base+'/terminal.json',s);assert s['child_ended'] and (s['returncode']==0)==(label not in ['BAD_UTF8','BAD_SCALAR']);readers.append(label)
goodgate=dict(freeze_exists=True,freeze_guard_returncode=0,freeze_guard_storage_events=[],freeze_guard_stop_reason=None,freeze_sha256='0'*64,committed_freeze_sha256='0'*64,all_bindings_and_module_identities_verified=True,freeze_guard_finished_before_gate=True,run_absent=True,permit_absent=True);assert gate(goodgate)
for key,value in [('freeze_exists',False),('freeze_guard_returncode',1),('committed_freeze_sha256','1'*64),('permit_absent',False)]:
 try:gate({**goodgate,key:value})
 except ValueError:cases.append('launchgate-refuse-'+key)
 else:raise AssertionError(key)
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,actual_native_binary_fixtures=positive_native,actual_staged_driver_cases=stages,real_owned_process_controls=controls,actual_reader_cases=readers,real_network_requests=0,per_item_HTTPResponse_fixtures_fresh=True,no_ZIP_parse_or_code=True));print(json.dumps(dict(status='PASS',checks=len(cases),stages=len(stages))))
