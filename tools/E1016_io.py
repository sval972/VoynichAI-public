from tools.E896_common import R,local,read,write,sha,now
BASE='results/E1016/v1';REG='data/metadata/E1016_preregistration.json';FREEZE='data/metadata/E1016_code_freeze.json';SPEC='data/metadata/E1016_input_spec.json';ROLE='EXTERNAL_CONTROL_FROZEN_MODEL_REPLICATION_DEVELOPMENT'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'];return g
def verify():
 for f in [REG,FREEZE]:
  for p,h in read(f)['bindings'].items():assert sha(p)==h,p
def inputs():
 verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E1016_launch_gate_v1');assert p['creator_pid']==g['worker_pid'] and p['freeze_SHA256']==sha(FREEZE) and p['opaque_only'] is True
 a=read('results/E1015/v1/independent_audit.json');role=read('results/E1015/v1/replication_role_declaration.json');assert a['prediction_pass'] is True and a['selection_digest_receipt_coherent'] is True and role['eligible'] is True and role['payload_read_permission']=='CLOSED'
 for name in ['inputs','pilot_inputs']:
  for d in read(SPEC)[name].values():assert sha(d['path'])==d['path_SHA256'] and sha(d['receipt'])==d['receipt_SHA256']
 for d in read(SPEC)['archives']:assert local(d['path']).stat().st_size==d['bytes'] and sha(d['path'])==d['SHA256']
def canonical(v):
 import json
 return (json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False)+'\n').encode('ascii')
