from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,ast
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text())
q=read('results/E798/v1/qualification.json');assert q['status']=='PASS' and q['no_network'] and len(q['driver_cases'])==7
g=read('logs/storage_resume_2026_10_03/E798_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert not (R/'data/raw/external_methods/E798').exists() and not (R/'results/E798/v1/run').exists()
paths=['tools/E798_contract.py','tools/E798_reference.py','tools/build_E798_runner.py','tools/run_E798.py','tools/run_E798_network_authorized.py','tools/qualify_E798.py','tools/freeze_E798.py','tools/audit_E798.py','tools/read_E798_ledger.py','tools/view_E798_next.py','experiments/E798_PRE_DATA_INTERPRETATION.md','data/metadata/E798_preregistration.json','results/OP005/v1/independent_audit_v2.json']
for p in paths:
    if p.endswith('.py'):ast.parse((R/p).read_text(),filename=p)
paths += [p.relative_to(R).as_posix() for p in (R/'results/E798/v1').rglob('*') if p.is_file()]
x=dict(utc=datetime.now(timezone.utc).isoformat(),before_requests=True,registration_commit='5ed7ace97',bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'data/metadata/E798_code_freeze.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
print('E798 qualified producer/separate checker/reader frozen before catalogue requests')
