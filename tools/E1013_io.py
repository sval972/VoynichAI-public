from tools.E896_common import R,local,read,write,sha,now
BASE='results/E1013/v1';REG='data/metadata/E1013_preregistration.json';FREEZE='data/metadata/E1013_code_freeze.json';SPEC='data/metadata/E1013_input_spec.json'
class Unsupported(Exception):pass
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'];return g
def verify():
 for f in [REG,FREEZE]:
  for p,h in read(f)['bindings'].items():assert sha(p)==h,p
def inputs():
 verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E1013_launch_gate_v1');assert p['creator_pid']==g['worker_pid'] and p['freeze_SHA256']==sha(FREEZE)
 supplement=read('data/metadata/E1013_selection_binding_supplement.json')
 for p,h in supplement['bindings'].items():assert sha(p)==h
 from tools.E1010_selection_A import load as A
 from tools.E1010_selection_B import load as B
 a=A(supplement['inputs']['A'],supplement['selection_logical_SHA256']);b=B(supplement['inputs']['B'],supplement['selection_logical_SHA256']);assert a==b and all(a[2*g]['key'][:2]==a[2*g+1]['key'][:2] for g in range(4))
 for d in read(SPEC)['inputs'].values():
  for e in [d['trajectories'],d['pixel_ledger']]+d['samples']:assert local(e['path']).stat().st_size==e['bytes'] and sha(e['path'])==e['SHA256']
def canonical(v):
 import json
 return (json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False)+'\n').encode('ascii')
