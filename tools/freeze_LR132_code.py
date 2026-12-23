from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
q=json.loads((R/'results/LR132/v1/qualification.json').read_text());assert q['status']=='PASS' and not (R/'literature/notes/LR132').exists()
for p,h in q['bindings'].items():assert sha(p)==h,p
paths=list(q['bindings'])+['results/LR132/v1/qualification.json','data/metadata/LR132_preregistration.json']
with (R/'data/metadata/LR132_code_freeze.json').open('x',encoding='utf-8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),before_search=True,bindings={p:sha(p) for p in paths}),f,indent=2);f.write('\n')
print('LR132 code frozen before searches')
