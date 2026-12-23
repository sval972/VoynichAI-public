from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
q=json.loads((R/'results/E780/v1/form_qualification_v2.json').read_text());assert q['status']=='PASS' and not (R/'literature/raw/E780').exists()
for p,h in q['bindings'].items():assert sha(p)==h,p
paths=list(q['bindings'])+['results/E780/v1/form_qualification_v2.json','data/metadata/E780_phaseA_amendment_v2.json']
with (R/'data/metadata/E780_form_code_freeze_v2.json').open('x',encoding='utf8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),before_preparation_GET=True,bindings={p:sha(p) for p in paths}),f,indent=2);f.write('\n')
print('E780raw-formproducer/independentchecker frozen before extra preparationGET')
