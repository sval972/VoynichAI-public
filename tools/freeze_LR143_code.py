from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,ast
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text())
assert read('results/LR143/v1/qualification.json')['status']=='PASS' and not (R/'literature/notes/LR143').exists()
g=read('logs/storage_resume_2026_10_03/LR143_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
paths=[p.relative_to(R).as_posix() for p in (R/'tools').glob('*LR143*.py')]+['data/metadata/LR143_preregistration.json']
for p in paths:
    if p.endswith('.py'):ast.parse((R/p).read_text(),filename=p)
paths += [p.relative_to(R).as_posix() for p in (R/'results/LR143/v1').rglob('*') if p.is_file()]
x=dict(utc=datetime.now(timezone.utc).isoformat(),before_source_calls=True,registration_commit='fa498414c',bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'data/metadata/LR143_code_freeze.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
print('LR143 producer/separate checker frozen before fixed search and primary holding opens')
