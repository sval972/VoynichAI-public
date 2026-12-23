from tools.E896_common import read,write,sha,local,now,R
BASE='results/E899/v1'
def verify():
 for label in ['preregistration','code_freeze']:
  for p,h in read('data/metadata/E899_'+label+'.json')['bindings'].items():assert sha(p)==h,p
def permit():
 verify();f=read('data/metadata/E899_code_freeze.json');p=read(BASE+'/launch_permit.json');g=read('logs/storage_resume_2026_10_03/OP_E899_launch_gate_v1_guard.json')
 assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events']and g['finished_utc']<now()and p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==sha('data/metadata/E899_code_freeze.json')and p['freeze_guard_SHA256']==sha('logs/storage_resume_2026_10_03/'+f['completed_freeze_guard_tag']+'_guard.json')
