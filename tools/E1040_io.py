from tools.E896_common import R,local,sha,now
from tools.E844_io import read,write
from tools.E991_ledger_io import canonical
BASE='results/E1040/v1';REG='data/metadata/E1040_preregistration.json';FREEZE='data/metadata/E1040_code_freeze.json';SPEC='data/metadata/E1040_input_spec.json'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events'];return g
def original():
 n=read('data/metadata/E1017_original_unsupported_absences_note.json');assert sha(n['original_audit'])==n['original_audit_SHA256']and all(not local(p).exists()for p in n['original_missing_score_group_paths'])
 for f in ['data/metadata/E1026_no_body_preservation_note.json','data/metadata/E1032_no_body_preservation_note.json']:
  n=read(f);assert sha(n['packet'])==n['packet_SHA256']and not local(n['original_missing_entity_path']).exists()
def verify():
 for f in [REG,FREEZE]:
  for p,h in read(f)['bindings'].items():assert sha(p)==h,p
 original()
def inputs():
 verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E1040_launch_gate_v1');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==sha(FREEZE)
def after(p):
 for d in p['inputs'].values():assert sha(d['path'])==d['path_SHA256']and sha(d['receipt'])==d['receipt_SHA256']
def validate(p,owned):
 spec=read(SPEC);assert type(p)is dict and set(p)==set(spec)and type(owned)is bool
 for key in spec:
  if key not in ['inputs','expected_records','logical_pair_cap']:assert type(p[key])is type(spec[key])and p[key]==spec[key]
 assert type(p['expected_records'])is int and 0<=p['expected_records']<=10000 and type(p['logical_pair_cap'])is int and 0<=p['logical_pair_cap']<=200000000 and type(p['inputs'])is dict and set(p['inputs'])=={'A','B'}
 for role,d in p['inputs'].items():
  assert type(d)is dict and set(d)==set(spec['inputs'][role])and type(d['rows'])is int and d['rows']==p['expected_records']
  if owned:assert all(local(d[k]).is_relative_to(local(BASE+'/qualification'))for k in ['path','receipt'])
  else:assert d==spec['inputs'][role]and p['expected_records']==spec['expected_records']and p['logical_pair_cap']==spec['logical_pair_cap']
 after(p)
