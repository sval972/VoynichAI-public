from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];B='literature/notes/LR146'
def now():return datetime.now(timezone.utc).isoformat()
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,v):
    x=(R/p).resolve();assert x.is_relative_to(R)
    with x.open('x',encoding='utf8') as f:json.dump(v,f,indent=2,ensure_ascii=True);f.write('\n')
def verify():
    for name in ['preregistration','code_freeze']:
        for p,h in read('data/metadata/LR146_'+name+'.json')['bindings'].items():assert sha(p)==h,p
def prepare():
    from tools.LR146_policy import plan
    verify();args=read('data/metadata/LR146_preregistration.json')['open_arguments'];assert plan(args)
    (R/B).mkdir(exist_ok=False);write(B+'/00_record_intent.json',dict(utc=now(),args=args,kind='record'));print(json.dumps(args))
