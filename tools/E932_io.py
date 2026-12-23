from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,decode,WORKER,owned
from tools.E896_common import write,sha,local,now
BASE='results/E932/v1';REG='data/metadata/E932_preregistration.json';FREEZE='data/metadata/E932_code_freeze.json'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events'];return g
def verify():
 for p in [REG,FREEZE]:
  for name,h in read(p)['bindings'].items():assert sha(name)==h,name
 for f in read(FREEZE)['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
def permit():
 verify();f=read(FREEZE);p=read(BASE+'/launch_permit.json');g=guard('OP_E932_launch_gate_v1')
 assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==sha(FREEZE)and p['freeze_guard_SHA256']==sha('logs/storage_resume_2026_10_03/'+f['completed_freeze_guard_tag']+'_guard.json')
