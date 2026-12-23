from tools import LR162_io as io
from tools.LR162_reference import EXPECTED,entity_ready,analyze,transfer_complete
from tools.LR162_entity import retained
from tools.LR154_verify import process
import hashlib

def check(out,raw):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');plan=io.read(out+'/plan.json');assert plan==dict(URLs=list(EXPECTED),max_GETs=6,per_entity_cap=2097152,total_entity_cap=12582912,no_redirect_retry_or_substitution=True,fixed_six_independent_metadata_requests=True)
 last=start['utc'];count=0;requests=[];analyses=[];total=0;required=True;transfers=[]
 for index in range(6):
  stem=out+f'/network_{index:02}'
  if not io.local(stem+'_launch.json').exists():break
  l,n=process(stem,[io.WORKER,'-X','utf8','tools/LR162_request.py',str(index),out,raw],start['parent_pid'],90,last,end['utc']);last=n['utc'];count+=1;requests.append(index)
  if n['returncode']!=0 or n['timeout']:required=False;break
  r,b=retained(out,raw,index);total+=len(b);intent=io.read(out+f'/network_{index:02}_start.json');assert intent['pid']==n['child_pid'] and intent['parent_pid']==start['parent_pid'] and intent['index']==index and intent['url']==EXPECTED[index] and intent['request_attempts']==1 and l['utc']<=intent['utc']<=r['utc']<=r['finished_utc']<=n['utc']
  estem=out+f'/entity_{index:02}'
  if not io.local(estem+'_launch.json').exists():required=False;break
  el,e=process(estem,[io.WORKER,'-X','utf8','tools/LR162_entity_worker.py',str(index),out,raw],start['parent_pid'],30,last,end['utc']);last=e['utc'];count+=1
  if e['returncode']!=0 or e['timeout']:required=False;break
  path=out+f'/entity_{index:02}_audit.json'
  if not io.local(path).is_file():required=False;break
  a=io.read(path);assert el['utc']<=a['utc']<=e['utc'] and a['index']==index and a['ready']==entity_ready(r,b,index) and a['receipt_sha256']==io.sha(out+f'/receipt_{index:02}.json') and a['body_bytes']==len(b) and a['body_sha256']==hashlib.sha256(b).hexdigest() and a['no_JSON_metadata_parse']is True
  path=out+f'/analysis_{index:02}.json'
  if not io.local(path).is_file():required=False;break
  actual=io.read(path);expected=analyze(r,b,index);assert actual['value']==expected and actual['index']==index and actual['producer_parse_performed']==a['ready'] and actual['receipt_sha256']==io.sha(out+f'/receipt_{index:02}.json') and e['utc']<=actual['utc']<=end['utc'];analyses.append(expected);transfers.append(transfer_complete(r))
  if not transfers[-1]:required=False;break
 assert count==end['owned_children_started'] and end['all_owned_children_ended'] and end['request_indices_started']==requests and end['analyses']==analyses and total<=12582912 and end['max_GETs']==6 and end['redirects_retries_followups_code_weights_images_native_body']==0
 complete=required and len(analyses)==6 and all(transfers) and not end['deadline_exceeded'] and end['seconds']<=720;assert complete==end['required_stages_complete'];identities=complete and all(a['ready'] for a in analyses);descriptors=identities and all(a['projection']['selected_wheel']is not None for a in analyses)
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='SIX_RELEASE_IDENTITIES_METADATA_ONLY' if identities else 'NOT_READY',P2='SIX_EXACT_WHEEL_DESCRIPTORS_ONLY' if descriptors else 'NOT_READY',P3='NO_PACKAGE_BYTES_INSTALL_RUNTIME_MODEL_OR_NATIVE_ADMISSION',analyses=analyses,actual_request_starts=len(requests),entity_bytes=total,all_owned_children_ended=True)
