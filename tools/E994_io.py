from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
from tools.E844_io import owned,WORKER
REG='data/metadata/E994_preregistration.json';FREEZE='data/metadata/E994_code_freeze.json';BASE='results/E994/v1';PAPER='papers/component_cipher_controls/v0.17';OLDPAPER='papers/component_cipher_controls/v0.16'
def guard(tag):
 v=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert v['worker_returncode']==0 and not v['stop_reason']and v['storage_events']==[];return v
def verify():
 for path in [REG,FREEZE]:
  for p,h in read(path)['bindings'].items():assert sha(p)==h,p
 old=read('data/metadata/E988_process_partial.json');assert all(not local(p).exists()for p in old['original_missing_paths'])and local('results/E988/v1/final_config.json').is_file()
def permit():
 verify();guard('OP_E994_launch_gate_v1');p=read(BASE+'/launch_permit.json');assert p['freeze_SHA256']==sha(FREEZE)and p['creator_pid']==guard('OP_E994_launch_gate_v1')['worker_pid']
