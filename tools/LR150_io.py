from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];B='literature/notes/LR150';O='results/LR150/v1'
def now():return datetime.now(timezone.utc).isoformat()
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,x):
 target=(R/p).resolve();assert target.is_relative_to(R)
 with target.open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
def verify():
 for name in ['preregistration','code_freeze']:
  for p,h in read('data/metadata/LR150_'+name+'.json')['bindings'].items():assert sha(p)==h,p
def prepare():
 from tools.LR150_policy import plan
 verify();a=read('data/metadata/LR150_preregistration.json')['args'];assert plan(a)
 (R/B).mkdir(exist_ok=False);write(B+'/00_intent.json',dict(utc=now(),args=a,kind='search'));print(json.dumps(a))
def freeze_evidence():
 from tools.LR150_policy import tool_text,assess
 verify();s,w=tool_text(read(B+'/00_return.json')['tool_result']);d=read(B+'/observations.json');assert d['decision']==assess(s,d) and d['wrapper']==w
 assert d['zero_opens'] and d['single_observer'] and not d['source_or_rules_admitted']
 paths=[p.relative_to(R).as_posix() for p in (R/B).glob('*') if p.is_file()]
 write(O+'/evidence_freeze.json',dict(utc=now(),closed=True,bindings={p:sha(p) for p in paths}))
