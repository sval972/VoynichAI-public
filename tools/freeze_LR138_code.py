from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
q=json.loads((R/'results/LR138/v1/qualification.json').read_text());assert q['status']=='PASS' and q['no_network'] and not (R/'literature/notes/LR138').exists()
g=json.loads((R/'logs/storage_resume_2026_10_03/LR138_qualification_v1_guard.json').read_text());assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
for p,h in q['bindings'].items():assert sha(p)==h,p
paths=list(q['bindings'])+['tools/freeze_LR138_code.py','results/LR138/v1/qualification.json','data/metadata/LR138_preregistration.json']
with (R/'data/metadata/LR138_code_freeze.json').open('x',encoding='utf8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),before_search=True,bindings={p:sha(p) for p in paths}),f,indent=2);f.write('\n')
print('LR138 producer/separate checker frozen before searches')
