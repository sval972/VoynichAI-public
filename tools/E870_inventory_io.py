from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,local,sha,now,owned,WORKER,scalar
from tools.E841_io import BUNDLED
BASE='results/E870/v1';REG='data/metadata/E870_preregistration.json'

def synthetic(p):return local(p).is_relative_to(local(BASE+'/qualification'))
def verify_release():
 for name in ['data/metadata/E870_preregistration.json','data/metadata/E870_preimport_overlay_immutability_addendum.json','data/metadata/E870_inventory_code_freeze.json']:
  for p,h in read(name)['bindings'].items():assert sha(p)==h,p
 for f in read('data/metadata/E870_inventory_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
 for p in read(REG)['profiles']:
  root=Path(p['allowed_payload_root']).resolve()
  for label in ['METADATA','RECORD']:
   path=Path(p[label+'_path']).resolve();assert path.is_relative_to(root) and hashlib.sha256(path.read_bytes()).hexdigest()==p[label+'_SHA256']
def assert_permit():
 p=read(BASE+'/inventory_launch_permit.json');g=read('logs/storage_resume_2026_10_03/OP_E870_inventory_launch_gate_v1_guard.json');assert p['inventory_code_freeze_SHA256']==sha('data/metadata/E870_inventory_code_freeze.json') and p['freeze_guard_SHA256']==sha('logs/storage_resume_2026_10_03/OP_E870_inventory_freeze_v1_guard.json') and g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and p['creator_pid']==g['worker_pid'] and g['started_utc']<=p['utc']<=g['finished_utc']<now()
def inputs(source):
 if source!=REG:assert synthetic(source);return read(source)['inputs']
 reg=read(REG);a=read('results/E869/v1/independent_audit.json');r=read('data/metadata/E869_preregistration.json');return dict(profiles=reg['profiles'],limits=dict(files=reg['payload_unique_file_cap'],bytes=reg['payload_total_byte_cap'],rows_per_profile=reg['record_row_per_profile_cap'],total_rows=reg['record_total_row_cap']),fixed_overlay=dict(site=str(local(r['overlay_site'])),files=a['projection']['files']))
