from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,ast
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text())
q=read('results/E797/v1/qualification.json');assert q['status']=='PASS' and q['no_network'] and len(q['driver_cases'])==7
g=read('logs/storage_resume_2026_10_03/E797_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert not (R/'data/raw/external_methods/E797').exists() and not (R/'results/E797/v1/run').exists()
paths=['tools/E797_contract.py','tools/E797_reference.py','tools/build_E797_runner.py','tools/run_E797.py','tools/run_E797_network_authorized.py','tools/qualify_E797.py','tools/freeze_E797.py','tools/audit_E797.py','tools/read_E797_metadata.py','tools/view_E797_next.py','experiments/E797_PRE_DATA_URL_PARSE_NOTE.md','data/metadata/E797_preregistration.json','tools/E796_contract.py']
for p in paths:
    if p.endswith('.py'):ast.parse((R/p).read_text(),filename=p)
paths += [p.relative_to(R).as_posix() for p in (R/'results/E797/v1').rglob('*') if p.is_file()]
x=dict(utc=datetime.now(timezone.utc).isoformat(),before_requests=True,registration_commit='ce4c2a26d',bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'data/metadata/E797_code_freeze.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
print('E797 qualified producer/separate checker/reader frozen before requests')
