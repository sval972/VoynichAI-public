from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s.replace(' UTC','+00:00'))
r=read('data/metadata/LR129_preregistration.json');e=read('results/LR129/v1/evidence_freeze.json');b=dict(r['bindings']);b.update(e['bindings'])
for p,h in b.items():assert sha(p)==h,p
a=r['lead'];assert read(a['source'])['result'][a['start']:a['end']]==a['literal']==r['url']
notes=sorted((R/'literature/notes/LR129').glob('*.json'));assert len(notes)==2
c,n=[read(p.relative_to(R).as_posix()) for p in notes];assert c['args']==n['args']==dict(open=[dict(ref_id=r['url'])],response_length='long')
assert stamp(r['utc'])<stamp(c['utc'])<=stamp(n['utc'])<stamp(e['utc'])
for a in e['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']=='(400) Timeout fetching'
assert len(e['anchors'])==1 and e['opens_clicks']==1 and e['unused_action_budget']==1 and e['scope_closed'] and e['failed_record_not_cached_snippet']
assert e['P1']=='NOT_READY_OPENED_METADATA' and e['P2']=='NOT_READY_LITERAL_COPY_ROUTE'
x=read('data/metadata/LR129_exposure_log.json');assert not x['pristine_evaluation_claimed'] and not x['book_bytes_admitted']
assert all(x[k]==0 for k in ['searches','finds','ordinary_GETs','views','OCR_explicit_text_extraction','native_DCS_CATMuS_protected_body_reads','new_native_images'])
for tag in ['registration','evidence_freeze']:
    g=read('logs/storage_resume_2026_10_03/LR129_'+tag+'_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_PROVENANCE',P1=e['P1'],P2=e['P2'],checked_bindings=len(b),anchors=1,opens_clicks=1,views=0,scope_closed=True,producer_imports=False,limits='Preservation/counts/failed return only; no source availability, identity, original rules or historical certification inferred.')
with (R/'results/LR129/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(v))
