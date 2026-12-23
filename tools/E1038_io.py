from tools.E896_common import R,local,sha,now
from tools.E844_io import read,write
from tools.E991_ledger_io import canonical
BASE='results/E1038/v1';REG='data/metadata/E1038_preregistration.json';FREEZE='data/metadata/E1038_code_freeze.json';SPEC='data/metadata/E1038_input_spec.json'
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
 verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E1038_launch_gate_v1');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==sha(FREEZE)
def after(p):
 for d in p['inputs'].values():assert local(d['path']).stat().st_size==d['bytes']and sha(d['path'])==d['SHA256']
def validate(p,owned):
 spec=read(SPEC);assert type(p)is dict and set(p)==set(spec)and type(owned)is bool
 for k in spec:
  if k not in ['inputs','expected']:assert type(p[k])is type(spec[k])and p[k]==spec[k]
 assert type(p['expected'])is dict and set(p['expected'])==set(spec['expected'])and all(type(v)is int and v>=0 for v in p['expected'].values())
 assert set(p['inputs'])=={'A','B'}
 for role,d in p['inputs'].items():
  assert type(d)is dict and set(d)==set(spec['inputs'][role])and type(d['bytes'])is int and 0<=d['bytes']<=p['source_cap']and type(d['source_index'])is int
  if owned:assert local(d['path']).is_relative_to(local(BASE+'/qualification'))
  else:assert d==spec['inputs'][role]and p['expected']==spec['expected']
 after(p)
def summarize(m,p):
 if m is None:return None
 e=p['expected'];rows=m['writers'];trn={r['writer_number']for r in rows if'trn'in r['roles']};tst={r['writer_number']for r in rows if'tst'in r['roles']}
 conditions=dict(expected_header_count=m['headers']==e['headers'],expected_trn_count=m['trn_records']==e['trn_records'],expected_tst_count=m['tst_records']==e['tst_records'],expected_trn_writers=len(trn)==e['trn_writers'],expected_tst_writers=len(tst)==e['tst_writers'],writer_role_disjoint=not trn.intersection(tst),writer_site_role_consistent=all(len(r['sites'])==len(r['roles'])==1 for r in rows),expected_records_per_writer=all(r['records']==e['records_per_writer']for r in rows),all_writer_numbers_present=[r['writer_number']for r in rows]==list(range(1,e['writer_labels']+1)))
 return dict(headers=m['headers'],trn_records=m['trn_records'],tst_records=m['tst_records'],trn_writers=len(trn),tst_writers=len(tst),conditions=conditions,primary=all(conditions.values()),test_character_or_body_decodes=0,coordinate_or_schema_parses=0)
