from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,ast
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text(encoding='utf8'))
q=read('results/LR144/v1/qualification.json');assert q['status']=='PASS' and q['no_network'] and q['negative_final_branches_qualified'] and len(q['actual_prepare_final_driver_cases'])==4
g=read('logs/storage_resume_2026_10_03/LR144_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'];assert not (R/'literature/notes/LR144').exists()
paths=[p.relative_to(R).as_posix() for p in R.glob('tools/*LR144*.py')]+['tools/LR143_policy.py','tools/LR143_reference.py','data/metadata/LR144_preregistration.json','logs/storage_resume_2026_10_03/LR144_qualification_v1.log','logs/storage_resume_2026_10_03/LR144_qualification_v1_guard.json']
paths+=[p.relative_to(R).as_posix() for p in (R/'results/LR144/v1').rglob('*') if p.is_file()]
for p in paths:
    if p.endswith('.py'):ast.parse((R/p).read_text(encoding='utf8'),filename=p)
x=dict(utc=datetime.now(timezone.utc).isoformat(),before_search=True,registration_commit='9f787facc',bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths},original_frozen_E799_gaps_unchanged=True)
with (R/'data/metadata/LR144_code_freeze.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
print(json.dumps(dict(before_search=True,bindings=len(paths),negative_final_qualified=True)))
