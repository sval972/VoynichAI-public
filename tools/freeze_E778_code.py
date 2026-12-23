from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
q=json.loads((R/'results/E778/v1/qualification.json').read_text());assert q['status']=='PASS'
assert not (R/'results/E778/v1/pages').exists() and not (R/'results/E778/v1/views').exists()
for p,h in q['bindings'].items():assert sha(p)==h,p
paths=list(q['bindings'])+['results/E778/v1/qualification.json','data/metadata/E778_preregistration.json']
v=dict(utc=datetime.now(timezone.utc).isoformat(),before_source_render_views=True,bindings={p:sha(p) for p in paths},renderer=q['renderer'])
with (R/'data/metadata/E778_code_freeze.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print('E778 code frozen before source render/views')
