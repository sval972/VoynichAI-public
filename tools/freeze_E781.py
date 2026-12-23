from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text())
q=read('results/E781/v1/qualification.json');assert q['status']=='PASS' and q['no_network'] and len(q['fixtures'])==36 and len(q['http_fixtures'])==9
g=read('logs/storage_resume_2026_10_03/E781_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert not (R/'data/raw/external_methods/E781').exists() and not (R/'results/E781/v1/run').exists()
paths=['tools/E781_contract.py','tools/E781_reference.py','tools/run_E781.py','tools/audit_E781.py','tools/qualify_E781.py','tools/freeze_E781.py','results/E781/v1/qualification.json','results/E781/v1/exclusive_fixture.json','data/metadata/E781_preregistration.json']
v=dict(utc=datetime.now(timezone.utc).isoformat(),before_actual_catalogue_data=True,registration_commit='275f3b7f2',bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'data/metadata/E781_code_freeze.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
print('E781 producer and independent checker frozen before any actual catalogue data')
