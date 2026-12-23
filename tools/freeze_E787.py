from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text())
q=read('results/E787/v1/qualification.json');assert q['status']=='PASS' and q['no_network'] and len(q['target_cases'])==30 and len(q['selection_cases'])==5
g=read('logs/storage_resume_2026_10_03/E787_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert not (R/'data/raw/external_methods/E787').exists() and not (R/'results/E787/v1/run').exists()
sq=read('results/E787/v1/supervisor_qualification.json');assert sq['status']=='PASS' and sq['no_network'] and len(sq['cases'])==5
sg=read('logs/storage_resume_2026_10_03/E787_supervisor_qualification_v1_guard.json');assert sg['worker_returncode']==0 and not sg['storage_events'] and not sg['stop_reason']
paths=['tools/E787_contract.py','tools/E787_reference.py','tools/run_E787.py','tools/run_E787_network_authorized.py','tools/audit_E787.py','tools/qualify_E787.py','tools/freeze_E787.py','tools/setup_E787_pipeline.py','results/E787/v1/qualification.json','results/E787/v1/exclusive_fixture.json','data/metadata/E787_preregistration.json','tools/E781_contract.py','tools/E781_reference.py','results/E781/v1/qualification.json']
paths+=['tools/qualify_E787_supervisor.py','results/E787/v1/supervisor_qualification.json']
paths += [p.relative_to(R).as_posix() for p in (R/'results/E787/v1/supervisor_fixtures').rglob('*') if p.is_file()]
out=dict(utc=datetime.now(timezone.utc).isoformat(),before_data=True,registration_commit='5c35b8469',bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'data/metadata/E787_code_freeze.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print('E787 producer AND independent checker frozen before any requests; unchanged reused gates bound')
