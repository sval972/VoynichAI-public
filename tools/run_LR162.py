from pathlib import Path
import sys,time,os,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import LR162_io as io
from tools.LR162_contract import URLS,CAP,TOTAL,plan,expected_plan,analyze,transfer_complete

def pipeline(out,raw,owner=io.owned,clock=time.monotonic):
 if out==io.BASE+'/run' or raw==io.RAW:assert out==io.BASE+'/run' and raw==io.RAW;io.verify();io.assert_launch_permit()
 else:assert io.synthetic(out) and io.synthetic(raw)
 io.local(out).mkdir();io.local(raw).mkdir(parents=True);begin=clock();io.write(out+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),deadline_seconds=720,max_GETs=6));io.write(out+'/plan.json',expected_plan());plan(io.read(out+'/plan.json'));children=[];analyses=[];reason='TOTAL_DEADLINE';indices=[]
 for index in range(6):
  left=720-(clock()-begin)
  if left<=0:reason='TOTAL_DEADLINE';break
  stem=out+f'/network_{index:02}';network=owner([io.WORKER,'-X','utf8','tools/LR162_request.py',str(index),out,raw],stem,min(90,left));children.append(network);io.write(stem+'_supervisor.json',network);indices.append(index)
  if network['returncode']!=0 or network['timeout'] or not network['child_ended']:reason='NETWORK_REQUIRED_STAGE_FAILED';break
  left=720-(clock()-begin)
  if left<=0:reason='TOTAL_DEADLINE';break
  estem=out+f'/entity_{index:02}';entity=owner([io.WORKER,'-X','utf8','tools/LR162_entity_worker.py',str(index),out,raw],estem,min(30,left));children.append(entity);io.write(estem+'_supervisor.json',entity)
  if entity['returncode']!=0 or entity['timeout'] or not entity['child_ended']:reason='ENTITY_REQUIRED_STAGE_FAILED';break
  if 720-(clock()-begin)<=0:reason='TOTAL_DEADLINE';break
  if not io.local(out+f'/entity_{index:02}_audit.json').exists():reason='ENTITY_AUDIT_MISSING';break
  checked=io.read(out+f'/entity_{index:02}_audit.json');receipt=io.read(out+f'/receipt_{index:02}.json');body=io.local(receipt['body_path']).read_bytes() if receipt['body_path'] else b'';value=analyze(receipt,body,index) if checked['ready'] else dict(ready=False,reason='HTTP_OR_TRANSFER_NOT_READY',projection=None);io.write(out+f'/analysis_{index:02}.json',dict(utc=io.now(),index=index,value=value,producer_parse_performed=checked['ready'],receipt_sha256=io.sha(out+f'/receipt_{index:02}.json')));analyses.append(value)
  if not transfer_complete(receipt):reason='INCOMPLETE_TRANSFER_STOPS_LATER_REQUESTS';break
  reason='ALL_SIX_METADATA_STAGES_COMPLETED' if index==5 else 'FIXED_NEXT_METADATA_REQUEST'
 elapsed=clock()-begin;complete=len(analyses)==6 and reason=='ALL_SIX_METADATA_STAGES_COMPLETED' and elapsed<=720
 io.write(out+'/summary.json',dict(utc=io.now(),seconds=elapsed,deadline_exceeded=elapsed>720,stop_reason=reason,required_stages_complete=complete,analyses=analyses,request_indices_started=indices,owned_children_started=len(children),all_owned_children_ended=all(x['child_ended'] for x in children),max_GETs=6,redirects_retries_followups_code_weights_images_native_body=0));print(json.dumps(dict(stop_reason=reason,metadata_stages=len(analyses),all_children_ended=True)));return complete
if __name__=='__main__':io.verify();pipeline(io.BASE+'/run',io.RAW)
