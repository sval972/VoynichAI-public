from pathlib import Path
import sys,os,time,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import LR155_io as io
from tools.LR155_contract import URLS,CAP,plan,analyze

def pipeline(out,raw,owner=io.owned,clock=time.monotonic):
 io.local(out).mkdir(exist_ok=False);io.local(raw).mkdir(parents=True,exist_ok=False);begin=clock();io.write(out+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),deadline_seconds=300,max_GETs=2));io.write(out+'/plan.json',dict(URLs=URLS,max_GETs=2,per_entity_cap=CAP,total_entity_cap=2*CAP,no_redirect_retry_or_substitution=True,second_request_requires_first_identity=True));assert plan(io.read(out+'/plan.json'));children=[];analysis=[];reason='TOTAL_DEADLINE';indices=[];failed=False
 for i in [0,1]:
  if i and not analysis[0]['ready']:break
  ready=False
  for stage,script,cap in [('network','LR155_request',90),('entity','LR155_entity_worker',30),('blob','LR155_blob_worker',30)]:
   left=300-(clock()-begin)
   if left<=0:failed=True;reason='TOTAL_DEADLINE';break
   stem=out+f'/{stage}_{i:02}';x=owner([io.WORKER,'-X','utf8','tools/'+script+'.py',str(i),out,raw],stem,min(cap,left));children.append(x);io.write(stem+'_supervisor.json',x)
   if stage=='network':indices.append(i)
   if x['returncode']!=0 or x['timeout']:failed=True;reason='REQUIRED_STAGE_FAILED';break
   if stage!='network':
    ap=out+f'/{stage}_{i:02}_audit.json'
    if not io.local(ap).exists():failed=True;reason='REQUIRED_AUDIT_MISSING';break
    if not io.read(ap)['ready']:reason=stage.upper()+'_NOT_READY';break
   if stage=='blob':ready=True
  if failed:break
  if 300-(clock()-begin)<=0:failed=True;reason='TOTAL_DEADLINE';break
  r=io.read(out+f'/receipt_{i:02}.json');b=io.local(r['body_path']).read_bytes() if r['body_path'] else b''
  value,body=analyze(r,b,i) if ready else (dict(ready=False,reason=reason,projection=None),None)
  if ready:
   ref=io.read(out+f'/blob_{i:02}_audit.json');assert value['ready'] and value['projection']==ref['projection'] and body==io.local(ref['reference_path']).read_bytes()
   io.local(out+f'/document_{i:02}.txt').open('xb').write(body)
  io.write(out+f'/analysis_{i:02}.json',dict(utc=io.now(),index=i,value=value,producer_parse_performed=ready,receipt_sha256=io.sha(out+f'/receipt_{i:02}.json')));analysis.append(value)
  if not value['ready']:break
  reason='TWO_DOCUMENT_STAGES_COMPLETED'
 elapsed=clock()-begin;complete=not failed and (len(analysis)==2 or len(analysis)==1 and not analysis[0]['ready']) and elapsed<=300
 io.write(out+'/summary.json',dict(utc=io.now(),seconds=elapsed,deadline_exceeded=elapsed>300,stop_reason=reason,required_stages_complete=complete,analyses=analysis,request_indices_started=indices,owned_children_started=len(children),all_owned_children_ended=all(x['child_ended'] for x in children),max_GETs=2,redirects_retries_followups_code_weights_images_native_body=0));print(json.dumps(dict(stop_reason=reason,documents=len(analysis),all_children_ended=True)));return complete
if __name__=='__main__':io.verify();pipeline(io.BASE+'/run',io.RAW)
