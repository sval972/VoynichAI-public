from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];B='literature/notes/LR151';O='results/LR151/v1'
def now():return datetime.now(timezone.utc).isoformat()
def read(p):return json.loads((R/p).read_text())
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,v):
 x=(R/p).resolve();assert x.is_relative_to(R)
 with x.open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
def verify():
 for label in ['preregistration','code_freeze']:
  for p,h in read('data/metadata/LR151_'+label+'.json')['bindings'].items():assert sha(p)==h,p
def prepare():
 from tools.LR151_policy import plan
 verify();args=read('data/metadata/LR151_preregistration.json')['open_arguments'];assert plan(args)
 (R/B).mkdir(exist_ok=False);write(B+'/00_intent.json',dict(utc=now(),args=args,kind='version-record'));print(json.dumps(args))
def freeze_evidence():
 from tools.LR151_policy import tool_text,observation
 verify();r=read(B+'/00_return.json');s,w=tool_text(r['tool_result']);d=read(B+'/observations.json');gates=observation(s,d)
 assert d['gates']==gates and d['wrapper']==w
 paths=[p.relative_to(R).as_posix() for p in (R/B).glob('*') if p.is_file()]
 write(O+'/evidence_freeze.json',dict(utc=now(),closed=True,gates=gates,bindings={p:sha(p) for p in paths}))
