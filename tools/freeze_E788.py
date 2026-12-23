from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text())
q=read('results/E788/v1/qualification.json');assert q['status']=='PASS' and q['no_network'] and len(q['lead_cases'])==29 and len(q['selection_cases'])==5
sq=read('results/E788/v1/supervisor_qualification.json');assert sq['status']=='PASS' and sq['no_network'] and len(sq['cases'])==5
for tag in ['qualification_v1','supervisor_qualification_v1']:
    g=read(f'logs/storage_resume_2026_10_03/E788_{tag}_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert not (R/'data/raw/external_methods/E788').exists() and not (R/'results/E788/v1/run').exists()
paths=['tools/E788_contract.py','tools/E788_reference.py','tools/run_E788.py','tools/run_E788_network_authorized.py','tools/audit_E788.py','tools/qualify_E788.py','tools/qualify_E788_supervisor.py','tools/freeze_E788.py','tools/setup_E788_pipeline.py','results/E788/v1/qualification.json','results/E788/v1/supervisor_qualification.json','results/E788/v1/exclusive_fixture.json','data/metadata/E788_preregistration.json','tools/E787_contract.py','tools/E787_reference.py','tools/E781_contract.py','tools/E781_reference.py','results/E781/v1/qualification.json']
paths += [p.relative_to(R).as_posix() for p in (R/'results/E788/v1/supervisor_fixtures').rglob('*') if p.is_file()]
out=dict(utc=datetime.now(timezone.utc).isoformat(),before_data=True,registration_commit='511e953cd',bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'data/metadata/E788_code_freeze.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print('E788 producer AND independent checker frozen before requests; reused gates unchanged')
