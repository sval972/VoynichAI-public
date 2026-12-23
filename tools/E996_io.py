from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,local,now
from tools.E844_io import read,decode,owned,WORKER
from tools.E996_runtime import snapshot
REG='data/metadata/E996_preregistration.json';FREEZE='data/metadata/E996_code_freeze.json';BASE='results/E996/v1';SOURCE='data/metadata/E996_source_spec.json'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events']and not g['stop_reason'];return g
def verify():
 old=read('data/metadata/E995_process_partial.json');assert old['actual_native_or_resource_cache_decodes']==old['actual_scientific_actors_started']==0 and old['original_final_not_backfilled_or_rerun']and all(not local(p).exists()for p in old['original_missing_paths'])
 for oldscope in ["E967","E968"]:
  a=read("data/metadata/"+oldscope+"_process_partial.json");assert a["actual_HEAD_calls_started"]==0 and all(not local(p).exists()for p in a["original_missing_paths"])
 for p in [REG,FREEZE]:
  for k,h in read(p)['bindings'].items():assert sha(k)==h,k
 assert snapshot()==read(FREEZE)['selected_runtime_snapshot']
 assert sha('results/E981/v1/independent_audit.json')=='8c6ed215447530955b1b39be4520fdac7d587050b08b1fefea1fe66af305aa3b'
 assert not local('results/E981/v1/reading/return.json').exists()
 for path,h in read(REG)['local_input_hash_bindings'].items():assert sha(path)==h,path
 old=read('data/metadata/E983_process_partial.json');assert all(not local(path).exists()for path in old['original_missing_paths'])
 old=read('data/metadata/E988_process_partial.json');assert all(not local(path).exists()for path in old['original_missing_paths'])
def permit():
 verify();f=read(FREEZE);g=guard('OP_E996_launch_gate_v1');p=read(BASE+'/launch_permit.json');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==sha(FREEZE)and p['completed_freeze_guard_SHA256']==sha('logs/storage_resume_2026_10_03/'+f['completed_freeze_guard_tag']+'_guard.json')
