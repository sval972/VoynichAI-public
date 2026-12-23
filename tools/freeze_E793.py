from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text())
q=read('results/E793/v1/qualification.json');assert q['status']=='PASS' and q['no_network'] and len(q['driver_cases'])==7
g=read('logs/storage_resume_2026_10_03/E793_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert not (R/'data/raw/external_methods/E793').exists() and not (R/'results/E793/v1/run').exists()
paths=['tools/E793_contract.py','tools/E793_reference.py','tools/build_E793_runner.py','tools/run_E793.py','tools/run_E793_network_authorized.py','tools/qualify_E793.py','tools/freeze_E793.py','tools/audit_E793.py','experiments/E793_PRE_DATA_PREFIX_NOTE.md','data/metadata/E793_preregistration.json','tools/E792_reference.py','tools/E791_reference.py']
paths += [p.relative_to(R).as_posix() for p in (R/'results/E793/v1').rglob('*') if p.is_file()]
x=dict(utc=datetime.now(timezone.utc).isoformat(),before_requests=True,registration_commit='818213502',bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'data/metadata/E793_code_freeze.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
print('E793 qualified producer and separate checker frozen before requests')
