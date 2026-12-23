from pathlib import Path
import sys,hashlib,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,local,sha,now,owned,WORKER,scalar
from tools.E841_io import BUNDLED
BASE='results/E874/v1';REG='data/metadata/E874_preregistration.json'
def synthetic(p):return local(p).is_relative_to(local(BASE+'/qualification'))
def verify_release():
 for source in [REG,'data/metadata/E874_code_freeze.json']:
  for p,h in read(source)['bindings'].items():assert sha(p)==h,p
 for f in read('data/metadata/E874_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
 from tools.E874_producer import record_path
 for p in read(REG)['profiles']:
  root=Path(p['allowed_payload_root']).resolve()
  for label in ['METADATA','RECORD']:
   src=record_path(p,os.path.relpath(p[label+'_path'],p['direct_site']));assert src.is_relative_to(root) and src.stat().st_size<=(2**21 if label=='METADATA' else 2**24) and hashlib.sha256(src.read_bytes()).hexdigest()==p[label+'_SHA256']
verify=verify_release
def assert_permit():
 p=read(BASE+'/launch_permit.json');g=read('logs/storage_resume_2026_10_03/OP_E874_launch_gate_v1_guard.json');assert p['code_freeze_sha256']==sha('data/metadata/E874_code_freeze.json') and p['freeze_guard_sha256']==sha('logs/storage_resume_2026_10_03/OP_E874_freeze_v1_guard.json') and g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and p['creator_pid']==g['worker_pid'] and g['started_utc']<=p['utc']<=g['finished_utc']<now()
def inputs(source):
 if source!=REG:assert synthetic(source);return read(source)['inputs']
 r=read(REG);old=read('data/metadata/E869_preregistration.json');a=read('results/E869/v1/independent_audit.json');return dict(profiles=r['profiles'],limits=r['limits'],fixed_overlay=dict(site=str(local(old['overlay_site'])),files=a['projection']['files']))
