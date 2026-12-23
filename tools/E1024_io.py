from tools.E896_common import R,local,sha,now
from tools.E844_io import read,write
BASE='results/E1024/v1';REG='data/metadata/E1024_preregistration.json';FREEZE='data/metadata/E1024_code_freeze.json';PAPER='papers/component_cipher_controls/v0.18';OLDPAPER='papers/component_cipher_controls/v0.17'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'];return g
def verify():
 for f in [REG,FREEZE]:
  for p,h in read(f)['bindings'].items():assert sha(p)==h,p
 n=read('data/metadata/E1017_original_unsupported_absences_note.json');assert sha(n['original_audit'])==n['original_audit_SHA256'] and all(not local(p).exists() for p in n['original_missing_score_group_paths'])
def permit():
 verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E1024_launch_gate_v1');assert p['creator_pid']==g['worker_pid'] and p['freeze_SHA256']==sha(FREEZE)
def context():
 out={}
 for e in read('data/metadata/E1024_context_inputs.json')['inputs']:
  assert sha(e['path'])==e['SHA256'];out[e['key']]=read(e['path'])
 return out
