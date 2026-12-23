from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,local,now,owned,WORKER,scalar,decode
from tools.E841_io import BUNDLED
BASE='results/E887/v1';REG='data/metadata/E887_preregistration.json';RAW='data/raw/local_models/E887'
def identity(path,cap=700*2**20,chunk=65536):
 p=Path(path);before=p.stat();assert p.is_file() and 0<=before.st_size<=cap;h=hashlib.sha256();n=0
 with p.open('rb') as f:
  while True:
   b=f.read(min(chunk,cap-n+1))
   if not b:break
   n+=len(b);assert n<=cap;h.update(b)
 after=p.stat();assert n==before.st_size==after.st_size and before.st_mtime_ns==after.st_mtime_ns;return dict(bytes=n,SHA256=h.hexdigest())
def sha(p):return identity(local(p))['SHA256']
def synthetic(p):return local(p).is_relative_to(local(BASE+'/qualification'))
def preserve_E884():
 a=read('data/metadata/E884_process_partial.json');assert a['actual_GETs_started']==0 and a['P0']=='PARTIAL_PRELAUNCH_FILESYSTEM_READINESS'
 for p in a['original_missing_paths']:assert not local(p).exists(),p
 assert list(local('results/E884/v1/run').iterdir())==[] and not local('data/raw/local_models/E884').exists()
def verify():
 preserve_E884()
 for name in ['preregistration','code_freeze']:
  for p,h in read('data/metadata/E887_'+name+'.json')['bindings'].items():assert sha(p)==h,p
 for f in read('data/metadata/E887_code_freeze.json')['runtime_files']:assert identity(Path(f['path']))['SHA256']==f['sha256']
 r=read(REG);n=r['native'];assert identity(Path(n['path']))=={k:n[k] for k in ['bytes','SHA256']}
def assert_permit():
 p=read(BASE+'/launch_permit.json');g=read('logs/storage_resume_2026_10_03/OP_E887_launch_gate_v1_guard.json');assert p['code_freeze_sha256']==sha('data/metadata/E887_code_freeze.json') and p['freeze_guard_sha256']==sha('logs/storage_resume_2026_10_03/OP_E887_freeze_v2_guard.json') and g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and p['creator_pid']==g['worker_pid'] and g['started_utc']<=p['utc']<=g['finished_utc']<now()
