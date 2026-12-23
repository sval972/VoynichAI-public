from pathlib import Path
import sys,email.message,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E913_io as io
from tools.E913_seed import URL,CAP
from tools.E913_reference import normalize
io.permit();io.guard('OP_E913_pipeline_v1');f=io.read(io.FREEZE);pipe=io.read(io.BASE+'/pipeline.json')
assert pipe['all_owned_children_ended']and pipe['deadline']==100
bindings={**f['bindings'],io.FREEZE:io.sha(io.FREEZE),io.BASE+'/pipeline.json':io.sha(io.BASE+'/pipeline.json')}
for path in io.local(io.BASE+'/run').iterdir():
 if path.is_file():bindings[path.relative_to(R).as_posix()]=io.sha(path.relative_to(R))
if io.local(io.RAW).exists():bindings[io.RAW]=io.sha(io.RAW)
missing=[];ap=io.BASE+'/run/acquisition.json'
if not io.local(ap).exists():missing.append('acquisition.json')
elif io.read(ap)['success']:missing +=[role+'.json'for role in ['producer','reference']if not io.local(io.BASE+'/run/'+role+'.json').exists()]
process_ok=pipe['seconds']<=100 and all(p['returncode']==0 and not p['timed_out']and p['reaped']for p in pipe['actors'])
common=dict(utc=io.now(),bindings=bindings,all_owned_children_ended=True,scope='DECLARED_ANNOTATION_ROUTE_METADATA_ONLY',
 no_dataset_asset_label_native_or_model_admission=True,shared_HTMLParser_limitation_explicit=True,original_final_once=True)
if missing or not process_ok:
 result=dict(**common,P0='PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='UNASSESSED',prediction_pass=None,metadata=None,
  missing_original_receipts=missing,actual_wire_GET_count=None,actual_network_bytes_received=None)
else:
 a=io.read(ap);assert a['URL']==URL and type(a['request_attempts'])is int and a['request_attempts']==1
 assert pipe['actors'][0]['script']=='tools/E913_request.py'and pipe['actors'][0]['args']==[]
 start=io.read(io.BASE+'/run/request_start.json');assert start['pid']==a['pid']==pipe['actors'][0]['pid']and start['URL']==URL
 if not a['success']:
  assert len(pipe['actors'])==1
  result=dict(**common,P0='PASS_SCOPED_PROVENANCE',P1='NOT_READY_DECLARED_ROUTE_UNAVAILABLE',prediction_pass=None,metadata=None,
   acquisition_success=False,error_type=a['error_type'],response_status=a.get('status'),retained_entity_bytes=a['retained_entity_bytes'],
   caller_attempts=1,receipt_not_universal_wire_observation=True,no_dataset_absence_or_failure_cause_inferred=True)
 else:
  p,q=[io.read(io.BASE+'/run/'+role+'.json')for role in ['producer','reference']]
  headers=io.read(io.BASE+'/run/response_headers.json');msg=email.message.Message()
  for k,v in headers['headers']:msg[k]=v
  raw=io.local(io.RAW).read_bytes();n=len(raw);expected=io.sha(io.RAW);lengths=msg.get_all('Content-Length',[])
  length_ok=not lengths or(len(lengths)==1 and lengths[0].isascii()and lengths[0].isdigit()and int(lengths[0])==n)
  checks=dict(exact_source=a['resolved_url']==headers['resolved_url']==URL,response200=a['status']==headers['status']==200,
   MIME=msg.get_content_type()=='text/html',declared_charset=msg.get_content_charset()in [None,'utf-8','UTF-8'],
   identity_encoding=msg.get('Content-Encoding','identity').casefold()in ['','identity'],
   exact_entity=n<=CAP and a['EOF']and a['entity_bytes']==a['retained_entity_bytes']==n and a['stream_SHA256']==a['retained_entity_SHA256']==expected,
   independently_checked_length=length_ok,actor_sequence=[v['script']for v in pipe['actors']]==['tools/E913_request.py','tools/E913_extract.py','tools/E913_extract.py'],
   actor_args=[v['args']for v in pipe['actors'][1:]]==[[role,io.RAW,io.BASE+'/run/'+role+'.json']for role in ['producer','reference']],
   roles=p['role']=='producer'and q['role']=='reference',independent_hashes=p['entity_SHA256']==q['entity_SHA256']==expected and p['entity_bytes']==q['entity_bytes']==n,
   metadata_agree=p['status']==q['status']and json.dumps(p['metadata'],sort_keys=True)==json.dumps(q['metadata'],sort_keys=True))
  ready=all(checks.values());admitted=ready and p['status']=='ANNOTATION_ROUTE_HTML_METADATA'
  if admitted:assert normalize(raw)==q['metadata']
  pred=bool(p['metadata']['prediction_pass'])if admitted else None
  result=dict(**common,P0='PASS_SCOPED_PROVENANCE'if ready else'NOT_READY_TECHNICAL_GATE',
   P1=('DOCUMENTARY_ANNOTATION_RELEASE_LEADS_ONLY'if pred else'HTML_METADATA_NO_COMPLETE_LEAD_SET')if admitted else'NOT_READY_HTML_CONTRACT',
   prediction_pass=pred,metadata=p['metadata']if admitted else None,gates=checks,acquisition_success=True,
   retained_entity_bytes=n,caller_attempts=1,receipt_not_universal_wire_observation=True,
   provider_self_description_not_independently_authenticated=True,raw_local_hash_bound_not_clone_availability=True)
io.write(io.BASE+'/independent_audit.json',result)
print('E913 original independent final retained; no raw HTML/headers/error/example values displayed.')
