from tools.E896_common import R,local,sha,now
from tools.E844_io import read,write
from tools.E991_ledger_io import canonical
BASE='results/E1037/v1';REG='data/metadata/E1037_preregistration.json';FREEZE='data/metadata/E1037_code_freeze.json';SPEC='data/metadata/E1037_input_spec.json'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'];return g
def original():
 n=read('data/metadata/E1017_original_unsupported_absences_note.json');assert sha(n['original_audit'])==n['original_audit_SHA256'] and all(not local(p).exists()for p in n['original_missing_score_group_paths'])
 for f in ['data/metadata/E1026_no_body_preservation_note.json','data/metadata/E1032_no_body_preservation_note.json']:
  n=read(f);assert sha(n['packet'])==n['packet_SHA256'] and not local(n['original_missing_entity_path']).exists()
def verify():
 for f in [REG,FREEZE]:
  for p,h in read(f)['bindings'].items():assert sha(p)==h,p
 original()
def inputs():
 verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E1037_launch_gate_v1');assert p['creator_pid']==g['worker_pid'] and p['freeze_SHA256']==sha(FREEZE) and p['opaque_only'] is True
def validate(p,out,owned):
 spec=read(SPEC);assert type(owned)is bool and type(p)is dict and set(p)==set(spec)
 assert all(type(p[k])is type(spec[k]) and p[k]==spec[k] for k in spec if k!='archive')
 d=p['archive'];assert type(d)is dict and set(d)==set(spec['archive']) and type(d['bytes'])is int and 22<=d['bytes']<=12*2**20 and type(d['directory_count'])is int and d['directory_count']==2
 assert local(out).is_relative_to(local(BASE)) and not local(out).exists()
 if owned:assert local(out).is_relative_to(local(BASE+'/qualification')) and local(d['path']).is_relative_to(local(BASE+'/qualification'))
 else:assert d==spec['archive']
 after(p)
def after(p):
 d=p['archive'];assert local(d['path']).stat().st_size==d['bytes'] and sha(d['path'])==d['SHA256']
