from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text())
q=read('results/E785/v1/qualification.json');assert q['status']=='PASS' and q['no_historical_text_extraction'] and len(q['locator_fixtures'])==22
g=read('logs/storage_resume_2026_10_03/E785_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert not (R/'results/E785/v1/run').exists()
caps=read('results/E785/v1/caps_qualification.json');assert caps['status']=='PASS' and caps['source_free'] and len(caps['fixtures'])==10
g=read('logs/storage_resume_2026_10_03/E785_caps_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
paths=q['AST_paths']+['tools/qualify_E785_caps.py','results/E785/v1/caps_qualification.json','data/metadata/E785_preregistration.json','tools/E777_literal_policy.py','results/E785/v1/qualification.json','results/E785/v1/runtime_qualification.json','results/E785/v1/runtime.stdout.bin','results/E785/v1/runtime.stderr.bin','results/E785/v1/exclusive_fixture.json']
for p,h in read('data/metadata/E785_preregistration.json')['bindings'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
out=dict(utc=datetime.now(timezone.utc).isoformat(),before_historical_text_extraction=True,registration_commit='efda999ed',bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'data/metadata/E785_code_freeze.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print('E785 producer and independent text-record checker frozen before source extraction')
