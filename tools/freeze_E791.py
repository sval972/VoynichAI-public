from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text())
assert not (R/'data/raw/external_methods/E791').exists() and not (R/'results/E791/v1/run').exists()
q=read('results/E791/v1/qualification.json');assert q['status']=='PASS' and q['no_network'] and len(q['driver_cases'])==7
g=read('logs/storage_resume_2026_10_03/E791_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
paths=['tools/E791_contract.py','tools/E791_reference.py','tools/build_E791_runner.py','tools/run_E791.py','tools/run_E791_network_authorized.py','tools/qualify_E791.py','tools/audit_E791.py','tools/freeze_E791.py','data/metadata/E791_preregistration.json']
paths += [p.relative_to(R).as_posix() for p in (R/'results/E791/v1').rglob('*') if p.is_file()]
x=dict(utc=datetime.now(timezone.utc).isoformat(),before_requests=True,registration_commit='771a9278b',bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'data/metadata/E791_code_freeze.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
print('E791 producer and separate checker frozen before requests')
