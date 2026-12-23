from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,local,now
from tools.E844_io import read
REG='data/metadata/E923_preregistration.json';FREEZE='data/metadata/E923_code_freeze.json';BASE='results/E923/v1';RAW='data/raw/annotation_metadata/E923/entity.bin'
URL='http://utopia.duth.gr/~ipratika/DIBCO2011/benchmark';CAP=2*2**20
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events']and not g['stop_reason'];return g
def verify():
 for name in [REG,FREEZE]:
  for p,h in read(name)['bindings'].items():assert sha(p)==h,p
 for x in read(FREEZE)['runtime_files']:assert hashlib.sha256(Path(x['path']).read_bytes()).hexdigest()==x['sha256']
def permit():
 verify();f=read(FREEZE);g=guard('OP_E923_launch_gate_v1');p=read(BASE+'/launch_permit.json')
 assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==sha(FREEZE)
 assert p['completed_freeze_guard_SHA256']==sha('logs/storage_resume_2026_10_03/'+f['completed_freeze_guard_tag']+'_guard.json');return g
