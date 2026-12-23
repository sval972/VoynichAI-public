from tools.E896_common import R,local,sha,now
from tools.E844_io import read,write
from tools.E991_ledger_io import canonical
BASE='results/E1046/v1';REG='data/metadata/E1046_preregistration.json';FREEZE='data/metadata/E1046_code_freeze_v2.json';SPEC='data/metadata/E1046_input_spec.json'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events'];return g
def original():
 from tools.E1045_io import original as prior
 prior()
 assert not local('data/metadata/E1046_code_freeze.json').exists()
def verify():
 for f in [REG,FREEZE]:
  for p,h in read(f)['bindings'].items():assert sha(p)==h,p
 original()
def inputs():
 verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E1046_launch_gate_v1');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==sha(FREEZE)
def after(p):
 for role in p['inputs'].values():
  for d in role.values():assert sha(d['path'])==d['path_SHA256']and sha(d['receipt'])==d['receipt_SHA256']
def validate(p,owned):
 s=read(SPEC);assert type(p)is dict and set(p)==set(s)and type(owned)is bool;variable=['inputs','expected_records','expected_supported','expected_unsupported','expected_source_correct','logical_membership_cap']
 for k in s:
  if k not in variable:assert type(p[k])is type(s[k])and p[k]==s[k]
 for k in variable[1:]:assert type(p[k])is int and 0<=p[k]<=20000
 assert p['expected_records']<=10000 and p['expected_supported']+p['expected_unsupported']==p['expected_records']and p['expected_source_correct']<=p['expected_supported']and set(p['inputs'])=={'A','B'}
 for role,ds in p['inputs'].items():
  assert type(ds)is dict and set(ds)=={'features','predictions'}
  for name,d in ds.items():
   assert type(d)is dict and set(d)==set(s['inputs'][role][name])and type(d['rows'])is int and d['rows']==p['expected_records']
   if owned:assert all(local(d[k]).is_relative_to(local(BASE+'/qualification'))for k in ['path','receipt'])
 if not owned:assert p==s
 after(p)
