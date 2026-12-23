import hashlib
from tools import LR155_io as io
from tools.LR155_reference import EXPECTED,entity_ready,check_blob
from tools.LR155_entity import retained
from tools.LR154_verify import process

def check(out,raw):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');plan=io.read(out+'/plan.json')
 assert plan==dict(URLs=list(EXPECTED),max_GETs=2,per_entity_cap=524288,total_entity_cap=1048576,no_redirect_retry_or_substitution=True,second_request_requires_first_identity=True)
 last=start['utc'];count=0;requests=[];analyses=[];total=0;required=True
 for i in [0,1]:
  if not io.local(out+f'/network_{i:02}_launch.json').exists():break
  if i:assert analyses[0]['ready'] is True
  stopped=False;blob=None;entity=None;r=None;b=b''
  for stage,script,cap in [('network','LR155_request',90),('entity','LR155_entity_worker',30),('blob','LR155_blob_worker',30)]:
   stem=out+f'/{stage}_{i:02}'
   if not io.local(stem+'_launch.json').exists():required=False;break
   l,x=process(stem,[io.WORKER,'-X','utf8','tools/'+script+'.py',str(i),out,raw],start['parent_pid'],cap,last,end['utc']);last=x['utc'];count+=1
   if stage=='network':requests.append(i)
   if x['returncode']!=0 or x['timeout']:required=False;break
   if stage=='network':
    r,b=retained(out,raw,i);total+=len(b);ns=io.read(out+f'/network_{i:02}_start.json');assert ns['pid']==x['child_pid'] and ns['parent_pid']==start['parent_pid'] and ns['index']==i and ns['url']==EXPECTED[i] and l['utc']<=ns['utc']<=r['utc']<=r['finished_utc']<=x['utc']
   else:
    ap=stem+'_audit.json'
    if not io.local(ap).exists():required=False;break
    a=io.read(ap);assert l['utc']<=a['utc']<=x['utc']
    if stage=='entity':
     entity=a;assert a['ready']==entity_ready(r,b,i) and a['receipt_sha256']==io.sha(out+f'/receipt_{i:02}.json') and a['body_bytes']==len(b) and a['body_sha256']==hashlib.sha256(b).hexdigest() and a['no_JSON_metadata_parse'] is True
    else:
     # New independent final digest receipts do not overwrite pipeline receipts.
     try:meta,body=check_blob(b,i,out+f'/final_blob_{i:02}');expected_ready=True
     except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):expected_ready=False;meta=None;body=None
     assert a['ready']==expected_ready
     if expected_ready:assert a['projection']==meta and io.local(a['reference_path']).read_bytes()==body
     blob=a
    if not a['ready']:stopped=True;break
  if not required:break
  p=io.read(out+f'/analysis_{i:02}.json');value=p['value'];ready=not stopped and blob is not None and blob['ready']
  assert p['receipt_sha256']==io.sha(out+f'/receipt_{i:02}.json') and p['producer_parse_performed']==ready and value['ready']==ready and last<=p['utc']<=end['utc']
  if ready:assert value['projection']==meta and io.local(out+f'/document_{i:02}.txt').read_bytes()==body
  else:assert value['projection'] is None
  analyses.append(value)
  if not ready:break
 complete=required and (len(analyses)==2 or len(analyses)==1 and not analyses[0]['ready']) and not end['deadline_exceeded'] and end['seconds']<=300
 assert end['request_indices_started']==requests and end['analyses']==analyses and end['owned_children_started']==count and end['all_owned_children_ended'] and total<=1048576 and end['max_GETs']==2 and end['redirects_retries_followups_code_weights_images_native_body']==0 and end['required_stages_complete']==complete
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='PINNED_DOCUMENT_BYTES_ONLY' if len(analyses)==2 and all(a['ready'] for a in analyses) else 'PARTIAL_OR_NOT_READY',P2='DOCUMENTARY_REVIEW_PENDING',P3='NO_MODEL_OR_NATIVE_ADMISSION',analyses=analyses,actual_request_starts=len(requests),entity_bytes=total,all_owned_children_ended=True)
