"""Project-local bounded IO; no scientific selector or network side effects."""
from pathlib import Path
from datetime import datetime, timezone
import json, hashlib
R=Path(__file__).resolve().parents[1]
BASE='results/E896/v1'
def now():return datetime.now(timezone.utc).isoformat()
def local(p):
 p=(R/p).resolve()
 if not p.is_relative_to(R):raise ValueError('outside project')
 return p
def read(p):return json.loads(local(p).read_bytes().decode('utf8'))
def write(p,x):
 q=local(p);q.parent.mkdir(parents=True,exist_ok=True)
 with q.open('x',encoding='utf8',newline='\n') as f:json.dump(x,f,ensure_ascii=True,indent=2,allow_nan=False);f.write('\n')
def sha(p):
 h=hashlib.sha256()
 with local(p).open('rb') as f:
  for b in iter(lambda:f.read(65536),b''):h.update(b)
 return h.hexdigest()
def verify():
 for kind in ['preregistration','code_freeze']:
  for p,h in read('data/metadata/E896_'+kind+'.json')['bindings'].items():
   if sha(p)!=h:raise ValueError('frozen binding changed')
def permit():
 verify();f=read('data/metadata/E896_code_freeze.json');p=read(BASE+'/launch_permit.json');g=read('logs/storage_resume_2026_10_03/OP_E896_launch_gate_v1_guard.json')
 assert p['freeze_SHA256']==sha('data/metadata/E896_code_freeze.json') and p['creator_pid']==g['worker_pid'] and g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
 assert g['finished_utc']<now() and p['freeze_guard_SHA256']==sha('logs/storage_resume_2026_10_03/'+f['completed_freeze_guard_tag']+'_guard.json')
