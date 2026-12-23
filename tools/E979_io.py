from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,local,now
from tools.E844_io import read,decode,owned,WORKER
REG='data/metadata/E979_preregistration.json';FREEZE='data/metadata/E979_code_freeze.json';BASE='results/E979/v1';SOURCE=BASE+'/raw/packet.json'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events']and not g['stop_reason'];return g
def verify():
 a=read("data/metadata/E968_process_partial.json");assert a["actual_HEAD_calls_started"]==0 and all(not local(p).exists()for p in a["original_missing_paths"])
 a=read("data/metadata/E967_process_partial.json");assert a["actual_HEAD_calls_started"]==0 and all(not local(p).exists()for p in a["original_missing_paths"])
 a=read('data/metadata/E976_process_partial.json');assert a['actual_claim_actors_started']==0 and all(not local(p).exists()for p in a['original_missing_paths'])
 a=read('data/metadata/E978_process_partial.json');assert a['actual_GET_calls_started']==0 and a['original_code_freeze_ABSENT']and all(not local(p).exists()for p in a['original_missing_paths'])
 for p in [REG,FREEZE]:
  for k,h in read(p)['bindings'].items():assert sha(k)==h,k
 for f in read(FREEZE)['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
 from tools.E979_runtime import snapshot
 assert snapshot()==read(FREEZE)['runtime_identity_snapshot']
def permit():
 verify();f=read(FREEZE);g=guard('OP_E979_launch_gate_v1');p=read(BASE+'/launch_permit.json');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==sha(FREEZE)and p['completed_freeze_guard_SHA256']==sha('logs/storage_resume_2026_10_03/'+f['completed_freeze_guard_tag']+'_guard.json')
