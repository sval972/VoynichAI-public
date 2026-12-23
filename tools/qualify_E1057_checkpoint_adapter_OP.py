from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1057_io_v2 as io
from tools.E1057_checkpoint_adapter import validate,context_check,EXPECTED,ACTUAL
g=dict(worker_returncode=0,storage_events=[],stop_reason=None,script='tools/E1057_actual_v2_OP.py',worker_pid=42,started_utc='B',finished_utc='D');i=dict(creator_pid=42,request_ordinal=1,url='https://export.arxiv.org/api/query?id_list=2609.20835v1',launch_permit_SHA256='p',utc='C');f=dict(completed_freeze_guard_tag='OP_E1057_freeze_v2');p=dict(freeze_SHA256='f',utc='A');base=[g,i,f,'f',p,'p',True];assert validate(*base);count=1
for pos,key,bad in [(0,'worker_returncode',1),(0,'worker_returncode',False),(0,'storage_events',[{}]),(0,'stop_reason','failure'),(0,'script','tools/E1057_actual_OP.py'),(0,'worker_pid',41),(0,'started_utc','Z'),(0,'finished_utc','A'),(1,'creator_pid',43),(1,'request_ordinal',True),(1,'request_ordinal',2),(1,'url','https://arxiv.org/'),(1,'launch_permit_SHA256','other'),(1,'utc','Z'),(2,'completed_freeze_guard_tag','OP_E1057_freeze_v1'),(4,'freeze_SHA256','other'),(4,'utc','Z')]:
 v=copy.deepcopy(base);v[pos][key]=bad
 try:validate(*v);ok=False
 except Exception:ok=True
 assert ok;count+=1
for pos,value in [(3,'other'),(5,'other'),(6,False),(6,None)]:
 v=copy.deepcopy(base);v[pos]=value
 try:validate(*v);ok=False
 except Exception:ok=True
 assert ok;count+=1
assert context_check();count+=1
paths=['tools/E1057_checkpoint_adapter.py','tools/qualify_E1057_checkpoint_adapter_OP.py','tools/checkpoint_E1057_v2_OP.py','tools/checkpoint_selected_scopes_target1_v40_stream.py','tools/checkpoint_selected_scopes_target1_v41_stream.py','tools/checkpoint_next_closed_scope_OP_v26.py'];io.write('data/metadata/E1057_checkpoint_adapter_qualification.json',dict(utc=io.now(),status='PASS',checks=count,bindings={p:io.sha(p)for p in paths},expected_absent_guard_not_created=EXPECTED,actual_completed_guard=ACTUAL,no_source_or_aggregate_reexecution=True));print('E1057 exact checkpoint guard/runtime adapter qualification PASS; '+str(count)+' checks.')
