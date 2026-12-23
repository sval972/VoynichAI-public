from pathlib import Path
from tools.E896_common import R,read,write,sha,local,now
from tools.E884_io import identity
BASE='results/E900/v1';REG='data/metadata/E900_preregistration.json'
def preserve():
 from tools.E888_io import preserve as old
 old();saved=read('data/metadata/E899_process_partial.json');assert all(not local(p).exists()for p in saved['original_missing_paths'])and list(local('results/E899/v1/raw').iterdir())==[]
def verify():
 preserve()
 for kind in ['preregistration','code_freeze']:
  for p,h in read('data/metadata/E900_'+kind+'.json')['bindings'].items():assert sha(p)==h,p
 reg=read(REG)
 for p,h in reg['source_bindings'].items():assert sha(p)==h,p
 w=reg['weight_source'];assert identity(local(w['path']),w['source_byte_cap'])=={k:w[k]for k in ['bytes','SHA256']}
 cfg=read('data/metadata/E900_worker_runtime_profile.json')
 for a in cfg['assets']:assert identity(Path(a['path']))=={k:a[k]for k in ['bytes','SHA256']}
 for f in read('data/metadata/E900_code_freeze.json')['runtime_files']:assert identity(Path(f['path']))['SHA256']==f['sha256']
def permit():
 verify();f=read('data/metadata/E900_code_freeze.json');p=read(BASE+'/launch_permit.json');g=read('logs/storage_resume_2026_10_03/OP_E900_launch_gate_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events']and not g['stop_reason']and p['creator_pid']==g['worker_pid']and p['code_freeze_SHA256']==sha('data/metadata/E900_code_freeze.json')and p['freeze_guard_SHA256']==sha('logs/storage_resume_2026_10_03/'+f['completed_freeze_guard_tag']+'_guard.json')and g['finished_utc']<now()
