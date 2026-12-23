from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text())
assert read('results/E795/v1/qualification.json')['status']=='PASS' and not (R/'results/E795/v1/diagnostic.json').exists()
g=read('logs/storage_resume_2026_10_03/E795_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
paths=['tools/E795_contract.py','tools/E795_reference.py','tools/E795_fixture_data.py','tools/qualify_E795.py','tools/run_E795.py','tools/audit_E795.py','tools/freeze_E795.py','data/metadata/E795_preregistration.json','results/E795/v1/qualification.json']
x=dict(utc=datetime.now(timezone.utc).isoformat(),before_diagnostic=True,registration_commit='040e4aba8',bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'data/metadata/E795_code_freeze.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
print('E795 producer and separate checker frozen before actual-source diagnostic')
