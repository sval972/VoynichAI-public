from pathlib import Path
import sys,hashlib,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,local,sha,now,owned,WORKER,scalar,decode
from tools.E841_io import BUNDLED
BASE='results/E883/v1';REG='data/metadata/E883_preregistration.json'
def synthetic(p):return local(p).is_relative_to(local(BASE+'/qualification'))
def inventory():
 from tools.E883_index import merge_current
 r=read(REG);assert sha(r['inventory_source'])==r['inventory_source_SHA256'] and sha(r['supplemental_inventory_source'])==r['supplemental_inventory_source_SHA256'];a=read(r['inventory_source']);s=read(r['supplemental_inventory_source']);assert a['P1']=='CURRENT_NONCACHE_PAYLOAD_INVENTORY_READY' and a['projection']['fixed_overlay_match'] and s['prediction_complete_52_current_identities_and_copies_agree'];value={**a['projection']};assert len(s['projection']['files'])==52;value['unique_files']=merge_current(value['unique_files'],s['projection']['files'],r['combined_index_count'],r['combined_index_SHA256']);return value
def verify():
 for source in [REG,'data/metadata/E883_code_freeze.json']:
  for p,h in read(source)['bindings'].items():assert sha(p)==h,p
 for f in read('data/metadata/E883_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
 from tools.E874_path_producer import record_path
 for p in read(REG)['profiles']:
  for label,cap in [('METADATA',2**21),('RECORD',2**24)]:
   src=record_path(p,os.path.relpath(p[label+'_path'],p['direct_site']));assert src.stat().st_size<=cap and hashlib.sha256(src.read_bytes()).hexdigest()==p[label+'_SHA256']
 for asset in read(REG)['assets']:
  path=Path(asset['path']);assert path.stat().st_size==asset['bytes'] and hashlib.sha256(path.read_bytes()).hexdigest()==asset['SHA256']
def assert_permit():
 p=read(BASE+'/launch_permit.json');g=read('logs/storage_resume_2026_10_03/OP_E883_launch_gate_v1_guard.json');assert p['code_freeze_sha256']==sha('data/metadata/E883_code_freeze.json') and p['freeze_guard_sha256']==sha('logs/storage_resume_2026_10_03/OP_E883_freeze_v1_guard.json') and g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and p['creator_pid']==g['worker_pid'] and g['started_utc']<=p['utc']<=g['finished_utc']<now()
