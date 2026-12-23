from tools.E896_common import R,local,read,write,sha,now
BASE='results/E1012/v1';REG='data/metadata/E1012_preregistration.json';FREEZE='data/metadata/E1012_code_freeze.json';SPEC='data/metadata/E1012_input_spec.json'
class Invalid(Exception):pass
class Unsupported(Exception):pass
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'];return g
def verify():
 for f in [REG,FREEZE]:
  for p,h in read(f)['bindings'].items():assert sha(p)==h,p
def inputs():
 verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E1012_launch_gate_v1');assert p['creator_pid']==g['worker_pid'] and p['freeze_SHA256']==sha(FREEZE)
 for entries in read(SPEC)['inputs'].values():
  for e in entries:assert local(e['path']).stat().st_size==e['bytes'] and sha(e['path'])==e['SHA256']
def canonical(v):
 import json
 return (json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False)+'\n').encode('ascii')
