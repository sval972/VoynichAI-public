from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text())
assert read('results/E796/v1/qualification.json')['status']=='PASS' and not (R/'results/E796/v1/run').exists()
g=read('logs/storage_resume_2026_10_03/E796_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
q2=read('results/E796/v1/reader_qualification_v2.json');assert q2['status']=='PASS' and q2['actual_reader_main_test'] and q2['source_free'] and q2['empty_object_preserved']
g=read('logs/storage_resume_2026_10_03/E796_reader_qualification_v2_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
paths=['tools/E796_contract.py','tools/E796_reference.py','tools/E796_fixture_data.py','tools/build_E796_code.py','tools/qualify_E796.py','tools/run_E796.py','tools/audit_E796.py','tools/freeze_E796.py','tools/read_E796_index.py','tools/view_E796_next.py','data/metadata/E796_preregistration.json','results/E796/v1/qualification.json','results/E796/v1/exclusive_fixture.json']
paths+=['tools/qualify_E796_reader_v2.py','experiments/E796_PRE_DATA_READER_CORRECTION.md']
paths += [p.relative_to(R).as_posix() for p in (R/'results/E796/v1').rglob('*') if p.is_file() and p.relative_to(R).as_posix() not in paths]
x=dict(utc=datetime.now(timezone.utc).isoformat(),before_extraction=True,registration_commit='c4348ef49',bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'data/metadata/E796_code_freeze.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
print('E796 new producer/separate checker/reader frozen before local extraction')
