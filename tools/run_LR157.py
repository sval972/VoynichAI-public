from pathlib import Path
import sys,os,time,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import LR157_io as io
from tools.LR157_contract import URLS,CAPS,plan,analyze

def pipeline(out,raw,owner=io.owned,clock=time.monotonic):
 io.local(out).mkdir(exist_ok=False);io.local(raw).mkdir(parents=True,exist_ok=False);begin=clock();io.write(out+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),deadline_seconds=240,max_GETs=2));io.write(out+'/plan.json',dict(URLs=URLS,max_GETs=2,per_entity_caps=CAPS,total_entity_cap=81920,no_redirect_retry_or_substitution=True,second_request_requires_first_document=True));assert plan(io.read(out+'/plan.json'));children=[];analysis=[];reason='TOTAL_DEADLINE';indices=[]
 for i in [0,1]:
  if i and not analysis[0]['ready']:reason='ROOT_IDENTITY_NOT_READY_NO_SECOND_REQUEST';break
  left=240-(clock()-begin)
  if left<=0:reason='TOTAL_DEADLINE';break
  stem=out+f'/network_{i:02}';n=owner([io.WORKER,'-X','utf8','tools/LR157_request.py',str(i),out,raw],stem,min(90,left));children.append(n);io.write(stem+'_supervisor.json',n);indices.append(i)
  if n['returncode']!=0 or n['timeout']:reason='NETWORK_REQUIRED_STAGE_FAILED';break
  left=240-(clock()-begin)
  if left<=0:reason='TOTAL_DEADLINE';break
  estem=out+f'/entity_{i:02}';e=owner([io.WORKER,'-X','utf8','tools/LR157_entity_worker.py',str(i),out,raw],estem,min(30,left));children.append(e);io.write(estem+'_supervisor.json',e)
  if e['returncode']!=0 or e['timeout']:reason='ENTITY_REQUIRED_STAGE_FAILED';break
  if 240-(clock()-begin)<=0:reason='TOTAL_DEADLINE';break
  if not io.local(out+f'/entity_{i:02}_audit.json').exists():reason='ENTITY_AUDIT_MISSING';break
  checked=io.read(out+f'/entity_{i:02}_audit.json');r=io.read(out+f'/receipt_{i:02}.json');b=io.local(r['body_path']).read_bytes() if r['body_path'] else b'';value=analyze(r,b,i) if checked['ready'] else dict(ready=False,reason='HTTP_OR_TRANSFER_NOT_READY',projection=None);io.write(out+f'/analysis_{i:02}.json',dict(utc=io.now(),index=i,value=value,producer_parse_performed=checked['ready'],receipt_sha256=io.sha(out+f'/receipt_{i:02}.json')));analysis.append(value)
  if value['ready']:io.local(out+f'/document_{i:02}.txt').open('xb').write(b)
  if not value['ready']:reason='ROOT_IDENTITY_NOT_READY_NO_SECOND_REQUEST' if i==0 else 'COMMIT_METADATA_NOT_READY';break
  reason='TWO_METADATA_STAGES_COMPLETED'
 elapsed=clock()-begin;complete=len(analysis)==2 or len(analysis)==1 and not analysis[0]['ready']
 if elapsed>240:complete=False;reason='TOTAL_DEADLINE'
 io.write(out+'/summary.json',dict(utc=io.now(),seconds=elapsed,deadline_exceeded=elapsed>240,stop_reason=reason,required_stages_complete=complete,analyses=analysis,request_indices_started=indices,owned_children_started=len(children),all_owned_children_ended=all(x['child_ended'] for x in children),max_GETs=2,redirects_retries_followups_code_weights_images_native_body=0));print(json.dumps(dict(stop_reason=reason,metadata_stages=len(analysis),all_children_ended=True)));return complete
if __name__=='__main__':io.verify();pipeline(io.BASE+'/run',io.RAW)
