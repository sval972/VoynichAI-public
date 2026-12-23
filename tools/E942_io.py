from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,local,now
from tools.E844_io import read,owned,WORKER
from tools.E841_io import BUNDLED,PDFINFO
REG='data/metadata/E942_preregistration.json';FREEZE='data/metadata/E942_code_freeze.json';BASE='results/E942/v1';RAW='data/raw/external_methods/E942/entity.bin'
URL='https://users.iit.demokritos.gr/~bgat/ICFHR_2016_DIBCO.pdf';CAP=8*1024*1024
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events']and not g['stop_reason'];return g
def verify():
 for name in [REG,FREEZE]:
  for p,h in read(name)['bindings'].items():assert sha(p)==h,p
 for f in read(FREEZE)['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
def permit():
 verify();f=read(FREEZE);g=guard('OP_E942_launch_gate_v1');p=read(BASE+'/launch_permit.json');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==sha(FREEZE)and p['freeze_guard_SHA256']==sha('logs/storage_resume_2026_10_03/'+f['completed_freeze_guard_tag']+'_guard.json')
