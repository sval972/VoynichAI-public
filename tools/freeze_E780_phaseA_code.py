from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
q=json.loads((R/'results/E780/v1/phaseA_qualification.json').read_text());assert q['status']=='PASS' and not (R/'literature/notes/E780').exists()
for p,h in q['bindings'].items():assert sha(p)==h,p
paths=list(q['bindings'])+['results/E780/v1/phaseA_qualification.json','data/metadata/E780_preregistration.json']
with (R/'data/metadata/E780_phaseA_code_freeze.json').open('x',encoding='utf8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),before_preparation=True,bindings={p:sha(p) for p in paths}),f,indent=2);f.write('\n')
print('E780preparation-only contract/independent audit frozen; data code deferred until docs')
