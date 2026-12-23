from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,local,now,owned,WORKER,scalar,decode
from tools.E841_io import BUNDLED
from tools.E884_io import identity
from tools.project_stream_hash_OP import sha
from tools.E888_io import inventory,preserve
BASE='results/E895/v1';REG='data/metadata/E895_preregistration.json'
def synthetic(p):return local(p).is_relative_to(local(BASE+'/qualification'))
def verify():
 preserve()
 for label in ['preregistration','code_freeze']:
  for p,h in read('data/metadata/E895_'+label+'.json')['bindings'].items():assert sha(p)==h,p
 r=read(REG);completion=read('data/metadata/E895_configuration_completion.json');assert sha(r['original_configuration_path'])==r['original_configuration_SHA256']and sha(r['completed_configuration_path'])==completion['completed_SHA256'];assert sha(r['original_checker_path'])==r['original_checker_SHA256']and sha(r['original_evaluation_code'])==r['original_evaluation_code_SHA256']
 for s in r['sources']:assert identity(local(s['path']),r['source_byte_cap'])=={k:s[k]for k in ['bytes','SHA256']}
 for p,h in r['artifact_bindings'].items():assert sha(p)==h,p
 aux=read('data/metadata/E895_auxiliary_inputs.json')
 for p,h in {**aux['original_run_provenance_bindings'],**aux['inventory_metadata_bindings']}.items():assert sha(p)==h,p
 b=r['BPE_asset'];assert identity(Path(b['path']),2**21)=={k:b[k]for k in ['bytes','SHA256']}
 for f in read('data/metadata/E895_code_freeze.json')['runtime_files']:assert identity(Path(f['path']))['SHA256']==f['sha256']
def assert_permit():
 f=read('data/metadata/E895_code_freeze.json');tag=f['completed_freeze_guard_tag'];p=read(BASE+'/launch_permit.json');g=read('logs/storage_resume_2026_10_03/OP_E895_launch_gate_v1_guard.json');assert p['code_freeze_sha256']==sha('data/metadata/E895_code_freeze.json')and p['freeze_guard_sha256']==sha('logs/storage_resume_2026_10_03/'+tag+'_guard.json')and g['worker_returncode']==0 and not g['storage_events']and not g['stop_reason']and p['creator_pid']==g['worker_pid']and g['started_utc']<=p['utc']<=g['finished_utc']<now()
