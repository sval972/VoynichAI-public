from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,local,sha,now,owned,WORKER,scalar
from tools.E841_io import BUNDLED
BASE='results/E864/v1';REG='data/metadata/E864_preregistration.json'
def synthetic(p):return local(p).is_relative_to(local(BASE+'/qualification'))
def verify():
 for name in ['preregistration','code_freeze']:
  for p,h in read('data/metadata/E864_'+name+'.json')['bindings'].items():assert sha(p)==h,p
 for f in read('data/metadata/E864_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
def assert_launch_permit():
 p=read(BASE+'/launch_permit.json');g=read('logs/storage_resume_2026_10_03/OP_E864_launch_gate_v1_guard.json');assert p['code_freeze_sha256']==sha('data/metadata/E864_code_freeze.json') and p['freeze_guard_sha256']==sha('logs/storage_resume_2026_10_03/OP_E864_freeze_v1_guard.json') and g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and p['creator_pid']==g['worker_pid'] and g['started_utc']<=p['utc']<=g['finished_utc']<now()

_original_verify=verify
def verify():
 _original_verify()
 from tools.E864_tooling import verify as tooling_verify
 tooling_verify()
