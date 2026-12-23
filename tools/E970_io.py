from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,local,now
from tools.E844_io import read,decode,owned,WORKER
REG='data/metadata/E970_preregistration.json';FREEZE='data/metadata/E970_code_freeze.json';BASE='results/E970/v1'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events']and not g['stop_reason'];return g
def verify():
 for oldscope in ["E967","E968"]:
  a=read("data/metadata/"+oldscope+"_process_partial.json");assert a["actual_HEAD_calls_started"]==0 and all(not local(p).exists()for p in a["original_missing_paths"])
 for name in [REG,FREEZE]:
  for p,h in read(name)['bindings'].items():assert sha(p)==h,p
 for x in read(FREEZE)['runtime_files']:assert hashlib.sha256(Path(x['path']).read_bytes()).hexdigest()==x['sha256']
def permit():
 verify();f=read(FREEZE);g=guard('OP_E970_launch_gate_v1');p=read(BASE+'/launch_permit.json')
 assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==sha(FREEZE)
 assert p['completed_freeze_guard_SHA256']==sha('logs/storage_resume_2026_10_03/'+f['completed_freeze_guard_tag']+'_guard.json');return g
