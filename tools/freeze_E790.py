from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text())
q=read('results/E790/v1/qualification.json');assert q['status']=='PASS' and q['no_network'] and len(q['driver_cases'])==7
g=read('logs/storage_resume_2026_10_03/E790_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert not (R/'data/raw/external_methods/E790').exists() and not (R/'results/E790/v1/run').exists()
paths=['tools/E790_contract.py','tools/E790_reference.py','tools/run_E790.py','tools/run_E790_network_authorized.py','tools/audit_E790.py','tools/qualify_E790.py','tools/freeze_E790.py','experiments/E790_STOP_INTERPRETATION_BEFORE_DATA.md','data/metadata/E790_preregistration.json','tools/run_E789.py','tools/E789_contract.py','tools/E789_reference.py','results/E789/v1/qualification.json','tools/E781_contract.py','tools/E781_reference.py']
paths += [p.relative_to(R).as_posix() for p in (R/'results/E790/v1').rglob('*') if p.is_file()]
out=dict(utc=datetime.now(timezone.utc).isoformat(),before_requests=True,registration_commit='1dc78c3f5',bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'data/metadata/E790_code_freeze.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print('E790 producer and separate checker frozen before field/query sources; conditional driver qualified')
