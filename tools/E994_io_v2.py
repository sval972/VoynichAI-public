from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
from tools.E844_io import owned,WORKER
from tools.E994_io import guard
REG='data/metadata/E994_preregistration.json';ORIGINAL_FREEZE='data/metadata/E994_code_freeze.json';FREEZE='data/metadata/E994_audit_code_freeze_v2.json';BASE='results/E994/v1';PAPER='papers/component_cipher_controls/v0.17';OLDPAPER='papers/component_cipher_controls/v0.16';MANIFEST='data/metadata/E994_stage_manifest.json'
def verify():
 a=read(FREEZE);old=read(ORIGINAL_FREEZE);archive=a['original_stage_manifest_archive'];assert sha(archive)==old['bindings'][MANIFEST]==a['original_stage_manifest_SHA256']
 for p,h in old['bindings'].items():assert sha(archive if p==MANIFEST else p)==h,p
 for p,h in a['bindings'].items():assert sha(p)==h,p
 for p,h in read(REG)['bindings'].items():assert sha(p)==h,p
 original=read('data/metadata/E988_process_partial.json');assert all(not local(p).exists()for p in original['original_missing_paths'])and local('results/E988/v1/final_config.json').is_file()
def permit():
 verify();oldpermit=read(BASE+'/launch_permit.json');assert oldpermit['freeze_SHA256']==sha(ORIGINAL_FREEZE)and oldpermit['creator_pid']==guard('OP_E994_launch_gate_v1')['worker_pid'];new=read(BASE+'/audit_v2_permit.json');assert new['freeze_SHA256']==sha(FREEZE)and new['creator_pid']==guard('OP_E994_authorize_call_v1')['worker_pid']
