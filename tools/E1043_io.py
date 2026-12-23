from tools.E896_common import R,local,sha,now
from tools.E844_io import read,write
from tools.E991_ledger_io import canonical
BASE='results/E1043/v1';REG='data/metadata/E1043_preregistration.json';FREEZE='data/metadata/E1043_code_freeze.json';SPEC='data/metadata/E1043_input_spec.json'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'];return g
def original():
 n=read('data/metadata/E1017_original_unsupported_absences_note.json');assert sha(n['original_audit'])==n['original_audit_SHA256'] and all(not local(p).exists() for p in n['original_missing_score_group_paths'])
 for f in ['data/metadata/E1026_no_body_preservation_note.json','data/metadata/E1032_no_body_preservation_note.json']:
  n=read(f);assert sha(n['packet'])==n['packet_SHA256']and not local(n['original_missing_entity_path']).exists()

def verify():
 for f in [REG,FREEZE]:
  for p,h in read(f)['bindings'].items():assert sha(p)==h,p
 original()
def config():
 s=read(SPEC);return {k:s[k] for k in ['raw','original','call']}
def inputs():
 verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E1043_launch_gate_v1');assert p['creator_pid']==g['worker_pid'] and p['freeze_SHA256']==sha(FREEZE)
def source():
 inputs();guard('OP_E1043_capture_receipt_v1');s=read('data/metadata/E1043_captured_source.json');assert s['tool_intent_SHA256']==sha(BASE+'/tool_intent.json') and s['freeze_SHA256']==sha(FREEZE)
 for p,h in s['bindings'].items():assert sha(p)==h
