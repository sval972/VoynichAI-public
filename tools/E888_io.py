from pathlib import Path
import sys,hashlib,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,local,now,owned,WORKER,scalar,decode
from tools.E841_io import BUNDLED
from tools.E884_io import identity
from tools.project_stream_hash_OP import sha
BASE='results/E888/v1';REG='data/metadata/E888_preregistration.json'
def synthetic(p):return local(p).is_relative_to(local(BASE+'/qualification'))
def inventory():
 from tools.E880_index import merge_current
 r=read(REG);assert sha(r['inventory_source'])==r['inventory_source_SHA256'] and sha(r['supplemental_inventory_source'])==r['supplemental_inventory_source_SHA256'];a=read(r['inventory_source']);s=read(r['supplemental_inventory_source']);assert a['P1']=='CURRENT_NONCACHE_PAYLOAD_INVENTORY_READY' and s['prediction_complete_52_current_identities_and_copies_agree'];v={**a['projection']};v['unique_files']=merge_current(v['unique_files'],s['projection']['files'],r['combined_index_count'],r['combined_index_SHA256']);return v
def preserve():
 from tools.E885_io import preserve_E884
 preserve_E884()
 for p in read('data/metadata/E870_process_partial.json')['original_runtime_missing_paths']+read('data/metadata/E872_process_partial.json')['original_missing_paths']+['data/metadata/E855_code_freeze.json','results/E855/v1/run','results/E855/v1/independent_audit.json','data/metadata/E873_preregistration.json','results/E875/v1/run/synthetic_probe.safetensors']:assert not local(p).exists(),p
 assert list(local('results/E867/v1/reading').iterdir())==[]
def verify():
 preserve()
 for name in ['preregistration','code_freeze']:
  for p,h in read('data/metadata/E888_'+name+'.json')['bindings'].items():assert sha(p)==h,p
 r=read(REG);w=r['weight_source'];assert identity(local(w['path']),w['source_byte_cap'])=={k:w[k] for k in ['bytes','SHA256']}
 for f in read('data/metadata/E888_code_freeze.json')['runtime_files']:assert identity(Path(f['path']))['SHA256']==f['sha256']
 from tools.E874_path_producer import record_path
 for p in r['profiles']:
  for label,cap in [('METADATA',2**21),('RECORD',2**24)]:
   src=record_path(p,os.path.relpath(p[label+'_path'],p['direct_site']));assert src.stat().st_size<=cap and hashlib.sha256(src.read_bytes()).hexdigest()==p[label+'_SHA256']
 for asset in r['assets']:
  p=Path(asset['path']);assert p.stat().st_size==asset['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==asset['SHA256']
def assert_permit():
 f=read('data/metadata/E888_code_freeze.json');tag=f['completed_freeze_guard_tag'];p=read(BASE+'/launch_permit.json');g=read('logs/storage_resume_2026_10_03/OP_E888_launch_gate_v1_guard.json');assert p['code_freeze_sha256']==sha('data/metadata/E888_code_freeze.json') and p['freeze_guard_sha256']==sha('logs/storage_resume_2026_10_03/'+tag+'_guard.json') and g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and p['creator_pid']==g['worker_pid'] and g['started_utc']<=p['utc']<=g['finished_utc']<now()
