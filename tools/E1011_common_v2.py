from tools.E896_common import R,local,read,write,sha,now
BASE='results/E1011/v1';REG='data/metadata/E1011_preregistration.json';FREEZE='data/metadata/E1011_code_freeze_v2.json';SPEC='data/metadata/E1011_input_spec.json'
class Grammar(Exception):pass
class Bound(Exception):pass
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'];return g
def verify():
 for f in [REG,FREEZE]:
  for p,h in read(f)['bindings'].items():assert sha(p)==h,p
def inputs():
 verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E1011_launch_gate_v2');assert p['creator_pid']==g['worker_pid'] and p['freeze_SHA256']==sha(FREEZE)
 for es in read(SPEC)['inputs'].values():
  for e in es:assert local(e['path']).stat().st_size==e['bytes'] and sha(e['path'])==e['SHA256']
def canonical(v):
 import json
 return (json.dumps(v,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode('ascii')
def failure(lines,offset,e):return dict(grammar=False if isinstance(e,Grammar) else None,lines=lines,summary=None,error=dict(offset=offset,category=str(e),kind=type(e).__name__),complete_accounting=False)
