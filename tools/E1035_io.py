from tools.E896_common import R,local,sha,now
from tools.E844_io import read,write
from tools.E991_ledger_io import canonical
BASE='results/E1035/v1';REG='data/metadata/E1035_preregistration.json';FREEZE='data/metadata/E1035_code_freeze.json';SPEC='data/metadata/E1035_input_spec.json';SOURCE=BASE+'/raw/packet.json'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'];return g
def original():
 n=read('data/metadata/E1017_original_unsupported_absences_note.json');assert sha(n['original_audit'])==n['original_audit_SHA256'] and all(not local(p).exists() for p in n['original_missing_score_group_paths'])
 n=read('data/metadata/E1026_no_body_preservation_note.json');assert sha(n['packet'])==n['packet_SHA256'] and not local(n['original_missing_entity_path']).exists()
 n=read('data/metadata/E1032_no_body_preservation_note.json');assert sha(n['packet'])==n['packet_SHA256'] and not local(n['original_missing_entity_path']).exists()

def verify():
 for f in [REG,FREEZE]:
  for p,h in read(f)['bindings'].items():assert sha(p)==h,p
 original()
def permit():
 verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E1035_launch_gate_v1');assert p['creator_pid']==g['worker_pid'] and p['freeze_SHA256']==sha(FREEZE)
def source():
 permit();g=guard('OP_E1035_request_v1');t=read(BASE+'/source_request_terminal.json');p=read(SOURCE);assert t['parent_pid']==g['worker_pid'] and t['child_pid']==p['creator_pid'] and p['parent_pid']==t['parent_pid'] and t['child_ended'] and t['returncode']==0 and not t['timeout'] and p['url']==read(SPEC)['url'] and p['method']=='GET'
 actual={f.relative_to(R).as_posix():sha(f.relative_to(R)) for f in local(BASE+'/raw').iterdir() if f.is_file()};assert actual==t['source_bindings']
