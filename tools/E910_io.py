from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,local,now,owned,WORKER,scalar
from tools.E896_common import sha
from tools.E841_io import BUNDLED,RENDERER
BASE='results/E910/v1';REG='data/metadata/E910_preregistration.json';FREEZE='data/metadata/E910_code_freeze.json'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events'];return g
def verify():
 for n in [REG,FREEZE]:
  for p,h in read(n)['bindings'].items():assert sha(p)==h,p
 for f in read(FREEZE)['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256'],f['path']
def permit():
 verify();f=read(FREEZE);p=read(BASE+'/launch_permit.json');g=guard('OP_E910_launch_gate_v1')
 assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==sha(FREEZE)
 assert p['freeze_guard_SHA256']==sha('logs/storage_resume_2026_10_03/'+f['completed_freeze_guard_tag']+'_guard.json')
def synthetic(path):return local(path).is_relative_to(local(BASE+'/qualification'))
def registration(path,out):
 if synthetic(out):assert synthetic(path)and read(path).get('SYNTHETIC')is True
 else:assert path==REG and out==BASE+'/work';permit()
 return read(path)
