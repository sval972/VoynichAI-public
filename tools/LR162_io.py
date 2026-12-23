from pathlib import Path
import hashlib,json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import decode,scalar,owned,WORKER,now
BASE='results/LR162/v1';RAW='data/raw/external_methods/LR162'
def local(p):
 x=(R/p).resolve()
 if not x.is_relative_to(R):raise ValueError('outside project')
 return x
def read(p):return decode(local(p).read_bytes())
def sha(p):return hashlib.sha256(local(p).read_bytes()).hexdigest()
def write(p,v):
 scalar(v)
 with local(p).open('x',encoding='utf8') as f:json.dump(v,f,indent=2,ensure_ascii=True,allow_nan=False);f.write('\n')
def verify():
 for n in ['preregistration','code_freeze']:
  for p,h in read('data/metadata/LR162_'+n+'.json')['bindings'].items():assert sha(p)==h,p
 for f in read('data/metadata/LR162_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']

def assert_launch_permit():
 p=read(BASE+'/launch_permit.json');g=read('logs/storage_resume_2026_10_03/OP_LR162_launch_gate_v1_guard.json');assert p['code_freeze_sha256']==sha('data/metadata/LR162_code_freeze.json') and p['freeze_guard_sha256']==sha('logs/storage_resume_2026_10_03/OP_LR162_freeze_v1_guard.json') and g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and p['creator_pid']==g['worker_pid'] and g['started_utc']<=p['utc']<=g['finished_utc']<now()

REG='data/metadata/LR162_preregistration.json'

def synthetic(p):return local(p).is_relative_to(local(BASE+'/qualification'))
