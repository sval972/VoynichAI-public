from tools.E896_common import R,local,sha,now
from tools.E844_io import read,write
from tools.E991_ledger_io import canonical
BASE='results/E1072/v1';REG='data/metadata/E1072_preregistration.json';FREEZE='data/metadata/E1072_code_freeze.json';SPEC='data/metadata/E1072_input_spec.json'
def guard(tag):
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events'];return g
def original():
 from tools.OP012_io import no_partial_backfill
 assert no_partial_backfill();stop=read('data/metadata/E1070_image_delivery_stop.json');assert all(not local(p).exists()for p in stop['original_missing_paths'])

def verify():
 for f in [REG,FREEZE]:
  for p,h in read(f)['bindings'].items():assert sha(p)==h,p
 original()
def permit():
 verify();p=read(BASE+'/launch_permit.json');g=guard('OP_E1072_launch_gate_v1');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==sha(FREEZE)
def after(p):
 d=read(p['capture_receipt']);assert d['raw_path']==p['raw']and d['original_path']==p['original']and sha(p['raw'])==d['raw_SHA256']and sha(p['original'])==d['original_SHA256']and local(p['raw']).stat().st_size==d['raw_bytes']and local(p['original']).stat().st_size==d['original_bytes'];return d
def inputs():
 permit();g=guard('OP_E1072_capture_receipt_v1');d=after(read(SPEC));assert d['creator_pid']==g['worker_pid']and d['intent_SHA256']==sha(BASE+'/tool_intent.json')
def validate(p,owned):
 s=read(SPEC);assert type(p)is dict and set(p)==set(s)and type(owned)is bool
 for k in s:
  if k not in ['raw','original','capture_receipt']:assert type(p[k])is type(s[k])and canonical(p[k])==canonical(s[k])
 for key in ['raw','original','capture_receipt']:
  assert type(p[key])is str
  if owned:assert local(p[key]).is_relative_to(local(BASE+'/qualification'))
 if not owned:assert p==s
 after(p)
