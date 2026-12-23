from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,ast
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
q=read('results/LR149/v1/qualification.json');assert q['status']=='PASS' and q['no_network'] and len(q['actual_prepare_final_driver_cases'])==10
g=read('logs/storage_resume_2026_10_03/LR149_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'];assert not (R/'literature/notes/LR149').exists()
paths=[p.relative_to(R).as_posix() for p in R.glob('tools/*LR149*.py')]+['tools/LR144_policy.py','tools/LR144_reference.py','tools/LR143_policy.py','tools/LR143_reference.py','data/metadata/LR149_preregistration.json','logs/storage_resume_2026_10_03/LR149_qualification_v1.log','logs/storage_resume_2026_10_03/LR149_qualification_v1_guard.json']
paths += [p.relative_to(R).as_posix() for p in (R/'results/LR149/v1').rglob('*') if p.is_file()]
for p in paths:
    if p.endswith('.py'):ast.parse((R/p).read_text(encoding='utf8'),filename=p)
x=dict(utc=datetime.now(timezone.utc).isoformat(),before_open=True,registration_commit='adc09626c',bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths},negative_final_qualification=True)
with (R/'data/metadata/LR149_code_freeze.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
print(json.dumps(dict(before_open=True,bindings=len(paths))))
