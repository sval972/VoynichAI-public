from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,local,now
from tools.E844_io import read,decode,owned,WORKER
REG='data/metadata/E966_preregistration.json';FREEZE='data/metadata/E966_code_freeze.json';BASE='results/E966/v1';SOURCE='results/E558/observed_child_metadata.json'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events']and not g['stop_reason'];return g
def verify():
 for p in [REG,FREEZE]:
  for k,h in read(p)['bindings'].items():assert sha(k)==h,k
 for f in read(FREEZE)['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
def permit():
 verify();f=read(FREEZE);g=guard('OP_E966_launch_gate_v1');p=read(BASE+'/launch_permit.json');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==sha(FREEZE)and p['completed_freeze_guard_SHA256']==sha('logs/storage_resume_2026_10_03/'+f['completed_freeze_guard_tag']+'_guard.json')
