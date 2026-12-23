from tools.E896_common import R,local,sha,now
from tools.E844_io import read,write
BASE='results/E1051/v1';REG='data/metadata/E1051_preregistration.json';FREEZE='data/metadata/E1051_code_freeze.json';PAPER='papers/component_cipher_controls/v0.20';OLDPAPER='papers/component_cipher_controls/v0.19'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'];return g
def verify():
 for f in [REG,FREEZE]:
  for p,h in read(f)['bindings'].items():assert sha(p)==h,p
 n=read('data/metadata/E1017_original_unsupported_absences_note.json');assert sha(n['original_audit'])==n['original_audit_SHA256'] and all(not local(p).exists() for p in n['original_missing_score_group_paths'])
 for f in ['data/metadata/E1026_no_body_preservation_note.json','data/metadata/E1032_no_body_preservation_note.json']:
  n=read(f);assert sha(n['packet'])==n['packet_SHA256']and not local(n['original_missing_entity_path']).exists()
 assert not local('results/E1043/v1/source_reading/whole_source_utf8.txt').exists()
 assert not local('results/E1047/v1/source_reading/whole_source_quoted_ascii.txt').exists()
 assert not local('data/metadata/E1046_code_freeze.json').exists()

def permit():
 verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E1051_launch_gate_v1');assert p['creator_pid']==g['worker_pid'] and p['freeze_SHA256']==sha(FREEZE)
def context():
 out={}
 for e in read('data/metadata/E1051_context_inputs.json')['inputs']:
  assert sha(e['path'])==e['SHA256'];out[e['key']]=read(e['path'])
 return out
