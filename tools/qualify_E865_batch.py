from pathlib import Path
from io import BytesIO,StringIO
from http.client import HTTPResponse
import sys,os,json,hashlib,copy,time,unittest,importlib.util
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E865_io as io,E865_contract as p
from tools.run_E865 import pipeline,validate_batch
from tools.E865_verify import check
from tools.E865_reader import text
from tools.E865_release_gate_contract import validate as gate
from src.corpus.http_entity_retention import retain_http_entity
OUT=io.BASE+'/qualification/batch';io.local(OUT).mkdir();cases=[]
body=b'PK\x03\x04SYNTHETIC_SIX_SOURCE_BATCH'
assets=[{**a,'expected_size':len(body),'expected_SHA256':hashlib.sha256(body).hexdigest()} for a in p.ASSETS]
class Socket:
 def __init__(self,b):self.b=b
 def makefile(self,mode):return BytesIO(self.b)

def fake(cmd,stem,timeout,refusal):
 out,raw=cmd[4:6];a=io.read(out+'/plan.json')['asset'];io.write(stem+'_launch.json',dict(utc=io.now(),child_pid=os.getpid(),parent_pid=os.getpid(),command=cmd,timeout_seconds=timeout,SYNTHETIC=True));io.write(out+'/network_00_start.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getpid(),index=0,url=a['URL'],request_attempts=1,SYNTHETIC=True));status=403 if refusal else 200
 response=HTTPResponse(Socket(('HTTP/1.1 '+str(status)+' SYNTHETIC\r\nContent-Type: application/octet-stream\r\nContent-Length: '+str(len(body))+'\r\n\r\n').encode()+body));response.begin();r=dict(utc=io.now(),index=0,url=a['URL'],resolved_url=a['URL'],method='GET',request_attempts=1,headers_sent=p.HEADERS,redirects_followed=0,credentials_or_cookies=False,proxy_handler='EMPTY_DIRECT_NO_PROXY',error=None,status=status,content_type='application/octet-stream',content_encoding='identity',body_path=raw+'/00_entity.bin',SYNTHETIC=True)
 with response:r['stream']=retain_http_entity(response,io.local(r['body_path']),byte_cap=p.CAP,expected_length=len(body))
 r.update(bytes=len(body),sha256=io.sha(r['body_path']),finished_utc=io.now());io.write(out+'/receipt_00.json',r);s=dict(utc=io.now(),child_pid=os.getpid(),parent_pid=os.getpid(),command=cmd,returncode=0,timeout=False,child_ended=True,SYNTHETIC=True)
 for key,b in [('stdout',b'SYNTHETIC_NO_REAL_GET\n'),('stderr',b'')]:
  path=stem+'_'+key+'.bin';io.local(path).open('xb').write(b);s[key]=b.decode();s[key+'_UTF8_valid']=True;s[key+'_raw']=dict(path=path,bytes=len(b),sha256=io.sha(path))
 return s

stages=[]
for mode in ['good','early_refusal','required_failed','required_timeout','required_missing','deadline','corrupt_batch_summary']:
 root=OUT+'/stage_'+mode;io.local(root).mkdir()
 def owner(cmd,stem,timeout):
  if cmd[0]==io.WORKER:
   index=int(io.local(cmd[4]).name)
   if index==2 and mode in ['required_failed','required_timeout']:return io.owned(cmd,stem,.000001 if mode=='required_timeout' else timeout)
   s=fake(cmd,stem,timeout,index==2 and mode=='early_refusal')
   if index==2 and mode=='required_missing':io.local(cmd[4]+'/receipt_00.json').rename(io.local(root+'/preserved_missing_receipt.json'))
   return s
  return io.owned(cmd,stem,timeout)
 ticks=iter([0,721,722]) if mode=='deadline' else None;complete=pipeline(root+'/run',root+'/raw',assets,owner=owner,clock=(lambda:next(ticks)) if ticks else time.monotonic)
 if mode=='corrupt_batch_summary':
  path=root+'/run/summary.json';v=io.read(path);io.local(path).rename(io.local(root+'/original_summary.json'));v['unrequested']=[5];io.write(path,v)
  try:check(root+'/run',root+'/raw')
  except AssertionError:stages.append(dict(mode=mode,corruption_rejected=True))
  else:raise AssertionError(mode)
 else:
  a=check(root+'/run',root+'/raw');assert (a['P0']=='PASS_SCOPED_PROVENANCE')==complete==(mode in ['good','early_refusal']);assert a['prediction_all_six_exact']==(mode=='good')
  if mode=='good':assert a['actual_GETs_started']==a['native_hash_children_started']==6 and a['entity_bytes']==6*len(body) and text(a).isascii()
  elif mode=='early_refusal':assert a['actual_GETs_started']==3 and a['native_hash_children_started']==2 and a['unrequested']==[3,4,5]
  stages.append(dict(mode=mode,P0=a['P0'],P1=a['P1'],requests=a['actual_GETs_started'],native_children=a['native_hash_children_started']))
for label,altered in [('wrong_order',list(reversed(assets))),('duplicate_source',[assets[0]]*6),('wrong_size',[{**assets[0],'expected_size':True}]+assets[1:]),('wrong_cap',[{**assets[0],'cap':1}]+assets[1:])]:
 try:validate_batch(altered,OUT+'/invalid_'+label,OUT+'/invalid_raw_'+label)
 except ValueError:cases.append(label)
 else:raise AssertionError(label)
assert all(not io.local(OUT+'/invalid_'+label).exists() for label in cases)
good=check(OUT+'/stage_good/run',OUT+'/stage_good/raw');bad=copy.deepcopy(good);bad['items'][0]['result']['byte_edition']='x'*12000
try:text(bad)
except ValueError:cases.append('summary_cap_refused')
else:raise AssertionError('summary cap')
spec=importlib.util.spec_from_file_location('E865_HTTP_fixture_module',R/'tests/test_http_entity_retention.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);module.ROOT=io.local(OUT+'/http_fixture_root');stream=StringIO();tests=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(module));io.local(OUT+'/HTTP_framing_tests.txt').open('x',encoding='utf8').write(stream.getvalue());assert tests.wasSuccessful() and tests.testsRun==13
goodgate=dict(freeze_exists=True,freeze_guard_returncode=0,freeze_guard_storage_events=[],freeze_guard_stop_reason=None,freeze_sha256='a'*64,committed_freeze_sha256='a'*64,all_bindings_and_module_identities_verified=True,freeze_guard_finished_before_gate=True,run_absent=True,permit_absent=True);gate(goodgate);gates=['good']
for key,value in [('freeze_exists',False),('freeze_guard_returncode',1),('freeze_guard_storage_events',[154]),('freeze_guard_stop_reason','STOP'),('committed_freeze_sha256','b'*64),('all_bindings_and_module_identities_verified',False),('freeze_guard_finished_before_gate',False),('run_absent',False),('permit_absent',False)]:
 try:gate({**goodgate,key:value})
 except ValueError:gates.append(key)
 else:raise AssertionError(key)
io.write(io.BASE+'/qualification_batch.json',dict(utc=io.now(),status='PASS',source_free=True,cases=cases,case_count=len(cases),actual_staged_batch_cases=stages,fresh_HTTPResponse_framing_tests=tests.testsRun,release_gate_cases=gates,real_network_requests=0,synthetic_receipts_not_real_requests=True,no_archive_or_target_imports=True));print(json.dumps(dict(status='PASS',batch_stages=len(stages),cases=len(cases),HTTPtests=tests.testsRun,gatecases=len(gates))))
