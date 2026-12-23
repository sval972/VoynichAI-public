from tools.E896_common import R,local,sha,now
from tools.E844_io import read,write
from tools.E991_ledger_io import canonical
BASE='results/E1026/v1';REG='data/metadata/E1026_preregistration.json';FREEZE='data/metadata/E1026_code_freeze.json';SPEC='data/metadata/E1026_input_spec.json';SOURCE=BASE+'/raw/packet.json'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'];return g
def verify():
 for f in [REG,FREEZE]:
  for p,h in read(f)['bindings'].items():assert sha(p)==h,p
 n=read('data/metadata/E1017_original_unsupported_absences_note.json');assert sha(n['original_audit'])==n['original_audit_SHA256'] and all(not local(p).exists() for p in n['original_missing_score_group_paths'])
def permit():
 verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E1026_launch_gate_v1');assert p['creator_pid']==g['worker_pid'] and p['freeze_SHA256']==sha(FREEZE)
def source():
 permit();g=guard('OP_E1026_request_v1');p=read(SOURCE);assert p['creator_pid']==g['worker_pid'] and p['method']=='HEAD' and p['entity_read_calls']==p['entity_retained_bytes']==0 and not local(BASE+'/raw/entity.bin').exists()
