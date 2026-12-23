from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text())
q=read('results/E783/v1/qualification.json');assert q['status']=='PASS' and q['no_network'] and len(q['target_cases'])==16 and len(q['selection_cases'])==4
g=read('logs/storage_resume_2026_10_03/E783_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert not (R/'data/raw/external_methods/E783').exists() and not (R/'results/E783/v1/run').exists()
paths=['tools/E783_contract.py','tools/E783_reference.py','tools/run_E783.py','tools/audit_E783.py','tools/qualify_E783.py','tools/freeze_E783.py','results/E783/v1/qualification.json','results/E783/v1/exclusive_fixture.json','data/metadata/E783_preregistration.json','tools/E781_contract.py','tools/E781_reference.py','results/E781/v1/qualification.json']
out=dict(utc=datetime.now(timezone.utc).isoformat(),before_data=True,registration_commit='3606ccb6b',bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'data/metadata/E783_code_freeze.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print('E783 frozen before any comparison request; unchanged E781 gate modules bound')
