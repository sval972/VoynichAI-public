from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.read_E794_index import payload
read=lambda p:json.loads((R/p).read_text())
q=read('results/E794/v1/qualification.json');assert q['status']=='PASS' and q['no_network'] and len(q['driver_cases'])==6
assert payload({})==(None,'SCHEMA_NOT_READY')
assert payload(dict(P2='TREE_PAGE_SCHEMA_ONLY',complete_index=True,pages=[{}]*5001,nodes=[]))==(None,'READING_BOUND_EXCEEDED')
assert payload(dict(P2='TREE_PAGE_SCHEMA_ONLY',complete_index=True,pages=[dict(pagetitle='x'*400001)],nodes=[]))==(None,'READING_BOUND_EXCEEDED')
t,e=payload(dict(P2='TREE_PAGE_SCHEMA_ONLY',complete_index=True,pages=[dict(pageptr=0)],nodes=[]));assert e is None and json.loads(t)==[dict(kind='page',pageptr=0)]
g=read('logs/storage_resume_2026_10_03/E794_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert not (R/'data/raw/external_methods/E794').exists() and not (R/'results/E794/v1/run').exists()
paths=['tools/E794_contract.py','tools/E794_reference.py','tools/E794_fixture_data.py','tools/build_E794_runner.py','tools/run_E794.py','tools/run_E794_network_authorized.py','tools/qualify_E794.py','tools/freeze_E794.py','tools/audit_E794.py','tools/read_E794_index.py','tools/view_E794_next.py','experiments/E794_PRE_DATA_RESOURCE_NOTE.md','data/metadata/E794_preregistration.json']
paths += [p.relative_to(R).as_posix() for p in (R/'results/E794/v1').rglob('*') if p.is_file()]
x=dict(utc=datetime.now(timezone.utc).isoformat(),before_requests=True,registration_commit='c45588faa',reading_payload_controls=4,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'data/metadata/E794_code_freeze.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
print('E794 producer/separate checker/reading controls frozen before request')
