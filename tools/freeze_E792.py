from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text())
q=read('results/E792/v1/qualification.json');assert q['status']=='PASS' and q['no_network'] and len(q['driver_cases'])==6
g=read('logs/storage_resume_2026_10_03/E792_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert not (R/'data/raw/external_methods/E792').exists() and not (R/'results/E792/v1/run').exists()
paths=['tools/E792_contract.py','tools/E792_reference.py','tools/build_E792_runner.py','tools/run_E792.py','tools/run_E792_network_authorized.py','tools/qualify_E792.py','tools/freeze_E792.py','tools/audit_E792.py','experiments/E792_PRE_DATA_ENCODING_NOTE.md','data/metadata/E792_preregistration.json']
paths += [p.relative_to(R).as_posix() for p in (R/'results/E792/v1').rglob('*') if p.is_file()]
x=dict(utc=datetime.now(timezone.utc).isoformat(),before_requests=True,registration_commit='72bb0b041',bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'data/metadata/E792_code_freeze.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
print('E792 code and separate checker frozen before metadata request')
