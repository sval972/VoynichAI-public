from tools.E896_common import R,local,read,write,sha,now
BASE='results/E1017/v1';REG='data/metadata/E1017_preregistration.json';FREEZE='data/metadata/E1017_code_freeze.json';SPEC='data/metadata/E1017_input_spec.json'
class Unsupported(Exception):pass
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'];return g
def verify():
 for f in [REG,FREEZE]:
  for p,h in read(f)['bindings'].items():assert sha(p)==h,p
def inputs():
 verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E1017_launch_gate_v1');assert p['creator_pid']==g['worker_pid'] and p['freeze_SHA256']==sha(FREEZE)
 a=read('results/E1016/v1/independent_audit.json');assert a['prediction_pass'] is True and a['all_full_member_files_identical'] is True
 s=read(SPEC);assert s['fixed_orientation']==4 and s['fixed_sample_value']==0 and s['pair_count']==52 and s['group_count']==26
 for d in s['inputs'].values():
  for e in d['members']:assert local(e['path']).stat().st_size==e['bytes']<=65536 and sha(e['path'])==e['SHA256']
def canonical(v):
 import json
 return (json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False)+'\n').encode('ascii')
