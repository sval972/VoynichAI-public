from tools import LR157_io as io
from tools.LR157_reference import EXPECTED,entity_ready,analyze
from tools.LR157_entity import retained
import hashlib
def process(stem,command,parent,cap,last,end):
 l=io.read(stem+'_launch.json');s=io.read(stem+'_supervisor.json');assert l['command']==s['command']==command and l['child_pid']==s['child_pid'] and l['parent_pid']==s['parent_pid']==parent and s['child_ended'] and 0<l['timeout_seconds']<=cap and last<=l['utc']<=s['utc']<=end
 for k in ['stdout','stderr']:assert io.sha(s[k+'_raw']['path'])==s[k+'_raw']['sha256']
 return l,s
def check(out,raw):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');p=io.read(out+'/plan.json');assert p==dict(URLs=list(EXPECTED),max_GETs=2,per_entity_caps=[65536,16384],total_entity_cap=81920,no_redirect_retry_or_substitution=True,second_request_requires_first_document=True)
 last=start['utc'];count=0;requests=[];analyses=[];bytes_total=0;required=True
 for i in [0,1]:
  nstem=out+f'/network_{i:02}'
  if not io.local(nstem+'_launch.json').exists():break
  if i:assert analyses[0]['ready'] is True
  l,n=process(nstem,[io.WORKER,'-X','utf8','tools/LR157_request.py',str(i),out,raw],start['parent_pid'],90,last,end['utc']);last=n['utc'];count+=1;requests.append(i)
  if n['returncode']!=0 or n['timeout']:required=False;break
  r,b=retained(out,raw,i);bytes_total+=len(b);ns=io.read(out+f'/network_{i:02}_start.json');assert ns['pid']==n['child_pid'] and ns['parent_pid']==start['parent_pid'] and ns['index']==i and ns['url']==EXPECTED[i] and ns['request_attempts']==1 and l['utc']<=ns['utc']<=r['utc']<=r['finished_utc']<=n['utc']
  estem=out+f'/entity_{i:02}'
  if not io.local(estem+'_launch.json').exists():required=False;break
  el,e=process(estem,[io.WORKER,'-X','utf8','tools/LR157_entity_worker.py',str(i),out,raw],start['parent_pid'],30,last,end['utc']);last=e['utc'];count+=1
  if e['returncode']!=0 or e['timeout']:required=False;break
  if not io.local(out+f'/entity_{i:02}_audit.json').exists():required=False;break
  a=io.read(out+f'/entity_{i:02}_audit.json');assert el['utc']<=a['utc']<=e['utc'] and a['index']==i and a['ready']==entity_ready(r,b,i) and a['receipt_sha256']==io.sha(out+f'/receipt_{i:02}.json') and a['body_bytes']==len(b) and a['body_sha256']==hashlib.sha256(b).hexdigest() and a['no_JSON_metadata_parse'] is True
  if not io.local(out+f'/analysis_{i:02}.json').exists():required=False;break
  projected=io.read(out+f'/analysis_{i:02}.json');expected=analyze(r,b,i);assert projected['value']==expected and projected['producer_parse_performed']==a['ready'] and projected['receipt_sha256']==io.sha(out+f'/receipt_{i:02}.json') and e['utc']<=projected['utc']<=end['utc'];analyses.append(expected)
  if expected['ready']:assert io.local(out+f'/document_{i:02}.txt').read_bytes()==b
  if not expected['ready']:break
 assert count==end['owned_children_started'] and end['all_owned_children_ended'] and end['request_indices_started']==requests and end['analyses']==analyses and bytes_total<=81920 and end['max_GETs']==2 and end['redirects_retries_followups_code_weights_images_native_body']==0
 complete=required and (len(analyses)==2 or len(analyses)==1 and not analyses[0]['ready']) and not end['deadline_exceeded'] and end['seconds']<=240;assert complete==end['required_stages_complete']
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='PINNED_DOCUMENT_BYTES_ONLY' if len(analyses)==2 and all(x['ready'] for x in analyses) else 'NOT_READY_OR_PARTIAL',P2='DOCUMENTARY_REVIEW_PENDING',P3='NO_MODEL_OR_NATIVE_ADMISSION',analyses=analyses,actual_request_starts=len(requests),entity_bytes=bytes_total,all_owned_children_ended=True)
