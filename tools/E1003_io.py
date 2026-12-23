from tools.E896_common import R,local,read,write,sha,now
BASE='results/E1003/v1';REG='data/metadata/E1003_preregistration.json';FREEZE='data/metadata/E1003_code_freeze.json';SOURCE='data/metadata/E1003_source_spec.json'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events']and g['finished_utc']<now();return g
def verify():
 for path in [REG,FREEZE]:
  for p,h in read(path)['bindings'].items():assert sha(p)==h,p
def permit():
 verify();g=guard('OP_E1003_launch_gate_v1');p=read(BASE+'/launch_permit.json');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==sha(FREEZE);guard('OP_E1003_freeze_v1')
def verify_source():
 permit();g=guard('OP_E1003_source_v1');t=read(BASE+'/source_run/terminal.json');started=read(BASE+'/raw/source_started.json');done=read(BASE+'/raw/source_complete.json');intent=read(BASE+'/tool_intent.json');authorizer=guard('OP_E1003_authorize_call_v1')
 assert t['returncode']==0 and not t['timeout']and t['child_ended']and t['parent_pid']==g['worker_pid']and started['pid']==done['pid']==t['child_pid']and started['parent_pid']==done['parent_pid']==g['worker_pid']
 assert intent['creator_pid']==authorizer['worker_pid']and intent['urls']==read(SOURCE)['urls']and started['intent_SHA256']==sha(BASE+'/tool_intent.json')and started['source_code_SHA256']==sha('tools/E1003_request.py')and done['two_predetermined_slots_ended']is True and done['no_retry_or_follow']is True
 for key,name in [('stdout_SHA256','stdout.bin'),('stderr_SHA256','stderr.bin')]:assert t[key]==sha(BASE+'/source_run/'+name)
 assert len(done['packets'])==2
 for slot,descriptor in enumerate(done['packets']):
  path=BASE+'/raw/'+str(slot)+'/packet.json';assert descriptor==dict(path=path,SHA256=sha(path));p=read(path);assert p['creator_pid']==t['child_pid']and p['parent_pid']==g['worker_pid']
