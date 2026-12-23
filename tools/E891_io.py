from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E884_io import identity
from tools.E844_io import read,write,local,now,owned,WORKER,scalar,decode
from tools.E841_io import BUNDLED
from tools.project_stream_hash_OP import sha
BASE='results/E891/v1';REG='data/metadata/E891_preregistration.json'
def synthetic(p):return local(p).is_relative_to(local(BASE+'/qualification'))
def verify():
 for name in ['preregistration','code_freeze']:
  for p,h in read('data/metadata/E891_'+name+'.json')['bindings'].items():assert sha(p)==h,p
 r=read(REG)
 for s in r['sources']:assert identity(local(s['path']),r['source_byte_cap'])=={k:s[k] for k in ['bytes','SHA256']}
 for f in read('data/metadata/E891_code_freeze.json')['runtime_files']:assert identity(Path(f['path']))['SHA256']==f['sha256']
 from tools.E885_io import preserve_E884
 preserve_E884()
def assert_permit():
 p=read(BASE+'/launch_permit.json');g=read('logs/storage_resume_2026_10_03/OP_E891_launch_gate_v1_guard.json');assert p['code_freeze_sha256']==sha('data/metadata/E891_code_freeze.json') and p['freeze_guard_sha256']==sha('logs/storage_resume_2026_10_03/OP_E891_freeze_v1_guard.json') and g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and p['creator_pid']==g['worker_pid'] and g['started_utc']<=p['utc']<=g['finished_utc']<now()
