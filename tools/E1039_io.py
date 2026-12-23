from tools.E896_common import R,local,sha,now
from tools.E844_io import read,write
from tools.E991_ledger_io import canonical
BASE='results/E1039/v1';REG='data/metadata/E1039_preregistration.json';FREEZE='data/metadata/E1039_code_freeze.json';SPEC='data/metadata/E1039_input_spec.json'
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
 verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E1039_launch_gate_v1');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==sha(FREEZE)
def after(p):
 for d in p['inputs'].values():assert local(d['path']).stat().st_size==d['bytes']and sha(d['path'])==d['SHA256']
def validate(p,owned):
 spec=read(SPEC);assert type(p)is dict and set(p)==set(spec)and type(owned)is bool
 variable=['inputs','TRAIN_writer_declaration','expected_records','expected_characters']
 for k in spec:
  if k not in variable:assert type(p[k])is type(spec[k])and p[k]==spec[k]
 for k in ['expected_records','expected_characters']:assert type(p[k])is int and 0<=p[k]<=10000
 assert type(p['TRAIN_writer_declaration'])is list and len(p['TRAIN_writer_declaration'])<=40;previous=0
 for row in p['TRAIN_writer_declaration']:
  assert type(row)is dict and set(row)=={'writer_number','site'}and type(row['writer_number'])is int and previous<row['writer_number']<=60 and row['site']in ['UJI','UPV'];previous=row['writer_number']
 assert type(p['inputs'])is dict and set(p['inputs'])=={'A','B'}
 for role,d in p['inputs'].items():
  assert type(d)is dict and set(d)=={'path','bytes','SHA256'}and type(d['bytes'])is int and 0<=d['bytes']<=p['source_cap']
  if owned:assert local(d['path']).is_relative_to(local(BASE+'/qualification'))
  else:assert d==spec['inputs'][role]and all(p[k]==spec[k]for k in variable if k!='inputs')
 after(p)
