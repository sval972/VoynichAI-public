from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
q=json.loads((R/'results/LR131/v1/qualification.json').read_text());assert q['status']=='PASS' and q['before_search'] and not (R/'literature/notes/LR131').exists()
for p,h in q['bindings'].items():assert sha(p)==h,p
paths=list(q['bindings'])+['results/LR131/v1/qualification.json','data/metadata/LR131_preregistration.json']
with (R/'data/metadata/LR131_code_freeze.json').open('x',encoding='utf-8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),before_search=True,bindings={p:sha(p) for p in paths}),f,indent=2);f.write('\n')
print('LR131 code and independent checker frozen before search')
