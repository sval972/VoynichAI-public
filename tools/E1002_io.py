from tools.E896_common import R,local,read,write,sha,now
BASE='results/E1002/v1';REG='data/metadata/E1002_preregistration.json';FREEZE='data/metadata/E1002_code_freeze.json';SOURCE='data/metadata/E1002_source_spec.json'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events']and g['finished_utc']<now();return g
def verify():
 for path in [REG,FREEZE]:
  for p,h in read(path)['bindings'].items():assert sha(p)==h,p
def permit():
 verify();g=guard('OP_E1002_launch_gate_v1');p=read(BASE+'/launch_permit.json');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==sha(FREEZE);guard('OP_E1002_freeze_v1')
