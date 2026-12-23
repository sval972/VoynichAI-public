from tools.E896_common import R,local,read,write,sha,now
BASE='results/E1009/v1';REG='data/metadata/E1009_preregistration.json';FREEZE='data/metadata/E1009_code_freeze.json';SPEC='data/metadata/E1009_input_spec.json'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events']and g['finished_utc']<now();return g
def verify():
 for p in [REG,FREEZE]:
  for f,h in read(p)['bindings'].items():assert sha(f)==h,f
def permit():
 verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E1009_launch_gate_v1');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==sha(FREEZE);guard('OP_E1009_freeze_v1')
def verify_inputs():
 permit();a=read('results/E1008/v1/independent_audit.json');assert a['prediction_pass']is True and a['complete_pairing_ledgers_identical']is True and a['projection']['secondary_prediction_pass']is True
 for role,d in read(SPEC)['inputs'].items():
  assert role in ['A','B']and sha(d['path'])==d['path_SHA256']==a['bindings'][d['path']]and sha(d['receipt'])==d['receipt_SHA256']==a['bindings'][d['receipt']]
