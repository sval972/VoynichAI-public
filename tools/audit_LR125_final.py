"""Independent direct metadata/provenance check; no producer helper imported."""
from pathlib import Path
from datetime import datetime, timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
def read(p):return json.loads((root/p).read_text())
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
r=read('data/metadata/LR125_preregistration.json');e=read('results/LR125/v1/evidence_freeze.json')
b=dict(r['bindings']);b.update(e['bindings'])
for p,h in b.items():assert sha(p)==h,p
original=read(r['source'])['result']
assert original[r['start']:r['end']]==r['literal_item_URL']
assert r['literal_item_URL']=='https://archive.org/details/dasschriftwesen06wattgoog'
notes=sorted((root/'literature/notes/LR125').glob('*.json'));assert len(notes)==1
n=read(notes[0].relative_to(root).as_posix())
assert n['args']==dict(open=[dict(ref_id=r['literal_item_URL'])],response_length='long')
assert 'is not accessible via this tool.' in n['result'] and 'Total lines: 1' in n['result']
a=e['anchor'];assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
assert e['P1']=='NOT_READY_INACCESSIBLE' and e['P2']==e['P3']=='NOT_READY'
assert e['managed_actions']==1 and all(e[k]==0 for k in ['ordinary_GETs','searches','finds','views'])
assert e['scope_closed'] and not e['original_rules_admitted'] and not e['PDF_contents_admitted']
for tag in ['LR125_registration_v1','LR125_evidence_freeze_v1']:
    g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json')
    assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
result=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',checked_bindings=len(b),anchors=1,
    P0='PASS_SCOPED_PROVENANCE',P1=e['P1'],P2=e['P2'],P3=e['P3'],managed_actions=1,views=0,
    producer_imports=False,shared_assumptions='Same saved managed representation, not external historical review',
    no_native_or_protected_body=True,scope_closed=True)
with (root/'results/LR125/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(result))
