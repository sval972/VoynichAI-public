from tools.E896_common import R,local,sha,now
from tools.E844_io import read,write
from tools.E991_ledger_io import canonical
BASE='results/E1049/v1';REG='data/metadata/E1049_preregistration.json';FREEZE='data/metadata/E1049_code_freeze.json';SPEC='data/metadata/E1049_input_spec_v2.json'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events'];return g
def original():
 from tools.E1048_io import original as prior
 prior();assert not local('results/E1047/v1/source_reading/whole_source_quoted_ascii.txt').exists()
def verify():
 for f in [REG,FREEZE]:
  for p,h in read(f)['bindings'].items():assert sha(p)==h,p
 original()
def inputs():
 verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E1049_launch_gate_v1');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==sha(FREEZE)
def after(p):
 for d in p['inputs'].values():assert sha(d['path'])==d['path_SHA256']and sha(d['receipt'])==d['receipt_SHA256']
def validate(p,owned):
 s=read(SPEC);assert type(p)is dict and set(p)==set(s)and type(owned)is bool
 variable=['inputs','TRAIN_writer_declaration','expected_records','expected_writers','expected_labels','logical_term_cap']
 for k in s:
  if k not in variable:assert type(p[k])is type(s[k])and p[k]==s[k]
 for k in variable[2:]:assert type(p[k])is int and 0<=p[k]<=(400000 if k=='logical_term_cap'else 10000)
 assert p['expected_writers']>0 and p['expected_labels']>1 and p['expected_records']==2*p['expected_writers']*p['expected_labels']<=10000
 assert type(p['TRAIN_writer_declaration'])is list and len(p['TRAIN_writer_declaration'])==p['expected_writers'];seen=set()
 for d in p['TRAIN_writer_declaration']:
  assert type(d)is dict and set(d)=={'writer_number','site'}and type(d['writer_number'])is int and 0<=d['writer_number']<=99 and d['site']in ['UJI','UPV']and d['writer_number']not in seen;seen.add(d['writer_number'])
 assert set(p['inputs'])=={'A','B'}
 for role,d in p['inputs'].items():
  assert type(d)is dict and set(d)==set(s['inputs'][role])and type(d['rows'])is int and d['rows']==p['expected_records']
  if owned:assert all(local(d[k]).is_relative_to(local(BASE+'/qualification'))for k in ['path','receipt'])
 if not owned:assert p==s
 after(p)
