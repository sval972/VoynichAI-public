from tools.E896_common import R,local,sha,now
from tools.E844_io import read,write
from tools.E991_ledger_io import canonical
BASE='results/E1045/v1';REG='data/metadata/E1045_preregistration.json';FREEZE='data/metadata/E1045_code_freeze.json';SPEC='data/metadata/E1045_input_spec.json'

def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events'];return g
def original():
 n=read('data/metadata/E1017_original_unsupported_absences_note.json');assert sha(n['original_audit'])==n['original_audit_SHA256']and all(not local(p).exists()for p in n['original_missing_score_group_paths'])
 for f in ['data/metadata/E1026_no_body_preservation_note.json','data/metadata/E1032_no_body_preservation_note.json']:
  n=read(f);assert sha(n['packet'])==n['packet_SHA256']and not local(n['original_missing_entity_path']).exists()
 assert not local('results/E1043/v1/source_reading/whole_source_utf8.txt').exists()
def verify():
 for f in [REG,FREEZE]:
  for p,h in read(f)['bindings'].items():assert sha(p)==h,p
 original()
def inputs():
 verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E1045_launch_gate_v1');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==sha(FREEZE)
def after(p):
 for d in p['inputs'].values():assert sha(d['path'])==d['path_SHA256']and sha(d['receipt'])==d['receipt_SHA256']
 for d in p['generated_controls'].values():assert local(d['path']).stat().st_size==d['bytes']and sha(d['path'])==d['SHA256']
def validate(p,owned):
 spec=read(SPEC);assert type(p)is dict and set(p)==set(spec)and type(owned)is bool
 variable=['inputs','expected_records','generated_controls','logical_cell_cap','logical_distance_cap']
 for k in spec:
  if k not in variable:assert type(p[k])is type(spec[k])and p[k]==spec[k]
 for k,maximum in [('expected_records',10000),('logical_cell_cap',200000000),('logical_distance_cap',100000000)]:assert type(p[k])is int and 0<=p[k]<=maximum
 for key in ['inputs','generated_controls']:assert type(p[key])is dict and set(p[key])=={'A','B'}
 for role,d in p['inputs'].items():
  assert type(d)is dict and set(d)==set(spec['inputs'][role])and type(d['rows'])is int and d['rows']==p['expected_records']
  if owned:assert all(local(d[k]).is_relative_to(local(BASE+'/qualification'))for k in ['path','receipt'])
 for role,d in p['generated_controls'].items():
  assert type(d)is dict and set(d)=={'path','SHA256','bytes'}and type(d['bytes'])is int and 0<d['bytes']<=1048576
  if owned:assert local(d['path']).is_relative_to(local(BASE+'/qualification'))
 if not owned:assert p==spec
 after(p)
