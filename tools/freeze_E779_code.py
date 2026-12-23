from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
q=json.loads((R/'results/E779/v1/qualification.json').read_text());assert q['status']=='PASS' and not (R/'results/E779/v1/admission').exists() and not (R/'data/raw/external_methods/E779').exists()
for p,h in q['bindings'].items():assert sha(p)==h,p
paths=list(q['bindings'])+['results/E779/v1/qualification.json','data/metadata/E779_preregistration.json']
for version in [1,2]:
    name=f'results/E779/prequalification_v{version}/preservation.json';failure=json.loads((R/name).read_text())
    for p,h in failure['bindings'].items():assert sha(p)==h,p
    paths+=list(failure['bindings'])+[name]
with (R/'data/metadata/E779_code_freeze.json').open('x',encoding='utf-8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),before_GET=True,bindings={p:sha(p) for p in paths}),f,indent=2);f.write('\n')
print('E779 qualified producer, independent HTML/entity/final checkers frozen before GET')
