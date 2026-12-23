from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text())
q=read('results/E789/v1/qualification.json');assert q['status']=='PASS' and q['no_network'] and len(q['supervisor_cases'])==3
g=read('logs/storage_resume_2026_10_03/E789_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert not (R/'data/raw/external_methods/E789').exists() and not (R/'results/E789/v1/run').exists()
paths=['tools/E789_contract.py','tools/E789_reference.py','tools/run_E789.py','tools/run_E789_network_authorized.py','tools/audit_E789.py','tools/qualify_E789.py','tools/freeze_E789.py','results/E789/v1/qualification.json','results/E789/v1/exclusive_fixture.json','data/metadata/E789_preregistration.json','tools/E781_contract.py','tools/E781_reference.py','results/E781/v1/qualification.json','results/OP005/v1/independent_audit_v2.json']+[c['launch_path'] for c in q['supervisor_cases']]
out=dict(utc=datetime.now(timezone.utc).isoformat(),before_API_request=True,registration_commit='ca34e08f6',bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'data/metadata/E789_code_freeze.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print('E789 producer/separate checker/actual process qualification frozen before one GET')
