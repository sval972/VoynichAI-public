from pathlib import Path
import sys,json,hashlib,copy,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E866_io as io,E866_contract as p,E866_reference as q
from tools.run_E866 import pipeline
from tools.E866_verify import check
from tools.E866_reader import text
OUT=io.BASE+'/qualification';io.local(OUT).mkdir(parents=True);cases=[]
body=b'PK\x03\x04SYNTHETIC_RETAINED_BYTES';asset={**p.ASSET,'expected_size':len(body),'expected_SHA256':hashlib.sha256(body).hexdigest()}
def receipt():return dict(url=asset['URL'],resolved_url=asset['URL'],status=200,content_type='SYNTHETIC_NON_ACCEPTED_MEDIA',content_encoding='identity',error=None,stream=dict(complete=True,eof_seen=True,termination='eof',exception=None,declared_length_matches=True))
def same(label,r,b=body,a=asset):
 v=p.inspect(r,b,a);assert v==q.inspect(r,b,a),label;cases.append(label);return v
v=same('media_refusal_retained_identity',receipt());assert v['prediction_status200_media_refusal'] and v['eligible_for_new_native']
for status in [403,True,None,200]:
 r=receipt();r['status']=status;v=same('status_'+str(status),r);assert v['original_status200']==(type(status)is int and status==200) and v['eligible_for_new_native']
for media in ['application/octet-stream','application/zip','application/x-wheel+zip','binary/octet-stream',None]:
 r=receipt();r['content_type']=media;v=same('media_'+str(media),r);assert v['original_media_in_allowlist']==(media in ['application/octet-stream','application/zip','application/x-wheel+zip'])
for key,value in [('complete',False),('eof_seen',False),('termination','byte_cap'),('exception',{}),('declared_length_matches',False)]:
 r=receipt();r['stream'][key]=value;v=same('transfer_'+key,r);assert v['original_precheck_replay']['reason']=='HTTP_TRANSFER_NOT_READY' and v['eligible_for_new_native']
for label,b,a in [('wrong_size',body[:-1],asset),('wrong_signature',b'BAD!'+body[4:],asset),('wrong_expected_hash',body,{**asset,'expected_SHA256':'b'*64})]:
 v=same(label,receipt(),b,a);assert not v['eligible_for_new_native']
v=p.inspect(receipt(),body,asset)
for native in [asset['expected_SHA256'],None,'b'*64]:assert p.finish(v,native)==q.finish(v,native) and p.finish(v,native)['retained_bytes_verified']==(native==asset['expected_SHA256']);cases.append('finish_'+str(len(cases)))
source=OUT+'/fixture.bin';rpath=OUT+'/receipt.json';io.local(source).open('xb').write(body);io.write(rpath,receipt());stages=[]
for mode in ['good','failed','timeout','deadline','wrong_expected_hash','corrupt_native','missing_edition','missing_supervisor']:
 out=OUT+'/stage_'+mode;profile={**asset,'expected_SHA256':'b'*64} if mode=='wrong_expected_hash' else asset
 def owner(cmd,stem,timeout):
  if mode=='failed':io.local(source).rename(io.local(OUT+'/preserved_missing_native_input.bin'))
  s=io.owned(cmd,stem,.000001 if mode=='timeout' else timeout)
  if mode=='failed':io.local(OUT+'/preserved_missing_native_input.bin').rename(io.local(source))
  return s
 ticks=iter([0,31,32]) if mode=='deadline' else None;complete=pipeline(out,source,rpath,profile,owner=owner,clock=(lambda:next(ticks)) if ticks else time.monotonic)
 if mode in ['corrupt_native','missing_edition','missing_supervisor']:
  path=out+'/native_SHA256_stdout.bin' if mode=='corrupt_native' else out+'/wcwidth-0.2.13-py2.py3-none-any.whl' if mode=='missing_edition' else out+'/native_SHA256_supervisor.json';io.local(path).rename(io.local(path+'.preserved'))
  if mode=='corrupt_native':io.local(path).open('xb').write(b'CORRUPT')
  try:check(out)
  except (AssertionError,FileNotFoundError):stages.append(dict(mode=mode,missing_or_corrupt_rejected=True))
  else:raise AssertionError(mode)
 else:
  a=check(out);assert (a['P0']=='PASS_SCOPED_PROVENANCE')==complete==(mode in ['good','wrong_expected_hash']) and (a['P1']=='RETAINED_BYTES_VERIFIED')==(mode=='good');stages.append(dict(mode=mode,P0=a['P0'],P1=a['P1']))
  if mode=='good':assert text(a).isascii()
old=io.read('results/E865/v1/qualification.json');batch=io.read('results/E865/v1/qualification_batch.json');assert old['status']==batch['status']=='PASS' and len(old['actual_native_binary_fixtures'])==3 and len(old['actual_reader_cases'])==5 and len(old['real_owned_process_controls'])==3 and batch['fresh_HTTPResponse_framing_tests']==13 and len(batch['release_gate_cases'])==10
io.write(io.BASE+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,case_count=len(cases),cases=cases,actual_staged_driver_cases=stages,reused_E865_native3_HTTP13_reader5_controls3_releasegate10_not_fresh=True,reused_qualification_bindings={x:io.sha(x) for x in ['results/E865/v1/qualification.json','results/E865/v1/qualification_batch.json']},actual_source_receipt_or_body_semantic_parse=False,new_requests=0));print(json.dumps(dict(status='PASS',cases=len(cases),stages=len(stages))))
