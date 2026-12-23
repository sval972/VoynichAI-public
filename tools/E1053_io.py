from tools.E896_common import R,local,sha,now
from tools.E844_io import read,write
from tools.E991_ledger_io import canonical
BASE='results/E1053/v1';REG='data/metadata/E1053_preregistration.json';FREEZE='data/metadata/E1053_code_freeze.json';SPEC='data/metadata/E1053_input_spec.json'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events'];return g
def original():
 from tools.E1050_io import original as prior
 prior()
def verify():
 for f in [REG,FREEZE]:
  v=read(f)
  for p,h in v['bindings'].items():assert sha(p)==h,p
  for p,h in v.get('local_input_hash_bindings',{}).items():assert sha(p)==h,p
 original()
def inputs():
 verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E1053_launch_gate_v1');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==sha(FREEZE)
def after(p):
 for d in p['inputs'].values():assert local(d['path']).stat().st_size==d['bytes']and sha(d['path'])==d['SHA256']
def validate(p,owned):
 s=read(SPEC);assert type(p)is dict and set(p)==set(s)and type(owned)is bool
 for k in s:
  if k!='inputs':assert type(p[k])is type(s[k])and p[k]==s[k]
 assert type(p['inputs'])is dict and set(p['inputs'])=={'A','B'}
 for role,d in p['inputs'].items():
  assert type(d)is dict and set(d)=={'path','bytes','SHA256'}and type(d['bytes'])is int and 0<=d['bytes']<=1048576
  if owned:assert local(d['path']).is_relative_to(local(BASE+'/qualification'))
 if not owned:assert p==s
 after(p)
