from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
q=read('results/LR148/v1/qualification.json');assert q['status']=='PASS' and len(q['actual_drivers'])==9
g=read('logs/storage_resume_2026_10_03/LR148_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
assert not (R/'literature/notes/LR148').exists()
paths=[p.relative_to(R).as_posix() for p in R.glob('tools/*LR148*.py')]
paths += ['tools/LR144_policy.py','tools/LR144_reference.py','tools/LR143_policy.py','tools/LR143_reference.py','data/metadata/LR148_preregistration.json','logs/storage_resume_2026_10_03/LR148_qualification_v1.log','logs/storage_resume_2026_10_03/LR148_qualification_v1_guard.json']
paths += [p.relative_to(R).as_posix() for p in (R/'results/LR148/v1').rglob('*') if p.is_file()]
out=dict(utc=datetime.now(timezone.utc).isoformat(),before_queries=True,registration_commit='f583d2525',bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'data/metadata/LR148_code_freeze.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print(json.dumps(dict(before_queries=True,bindings=len(paths))))
