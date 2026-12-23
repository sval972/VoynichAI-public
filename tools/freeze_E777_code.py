from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
q=json.loads((R/'results/E777/v1/qualification.json').read_text());assert q['status']=='PASS' and q['literal_cases']==24
assert not (R/'results/E777/v1/manual_notes').exists() and not (R/'results/E777/v1/text').exists()
for p,h in q['bindings'].items():assert sha(p)==h,p
paths=list(q['bindings'])+['results/E777/v1/qualification.json','data/metadata/E777_preregistration.json','tools/run_with_storage_base_guard_v4.py']
v=dict(utc=datetime.now(timezone.utc).isoformat(),before_manual_views_and_text=True,source_free_scope_literal_qualification='PASS',shared_embedded_layer_not_independent_witnesses=True,bindings={p:sha(p) for p in paths})
with (R/'data/metadata/E777_code_freeze.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(dict(status='FROZEN',paths=len(paths),before_views_text=True)))
