from tools.E896_common import R,local,read,write,sha,now
from tools.E991_ledger_io import canonical
BASE='results/E1019/v1';REG='data/metadata/E1019_preregistration.json';FREEZE='data/metadata/E1019_code_freeze.json';SPEC='data/metadata/E1019_input_spec.json'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'];return g
def original():
 n=read('data/metadata/E1017_original_unsupported_absences_note.json');assert sha(n['original_audit'])==n['original_audit_SHA256'] and all(not local(p).exists() for p in n['original_missing_score_group_paths'])
def verify():
 for f in [REG,FREEZE]:
  for p,h in read(f)['bindings'].items():assert sha(p)==h,p
 original()
def config():
 s=read(SPEC);return dict(epsilons=[[1,n] for n in s['n_values']],qs=[[q,1] for q in s['q_values']])
def inputs():
 verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E1019_launch_gate_v1');assert p['creator_pid']==g['worker_pid'] and p['freeze_SHA256']==sha(FREEZE)
