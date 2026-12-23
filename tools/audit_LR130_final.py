from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s.replace(' UTC','+00:00'))
r=read('data/metadata/LR130_preregistration.json');e=read('results/LR130/v1/evidence_freeze.json');b=dict(r['bindings']);b.update(e['bindings'])
for p,h in b.items():assert sha(p)==h,p
a=r['lead'];assert read(a['source'])['result'][a['start']:a['end']]==a['literal']==r['url']
notes=sorted((R/'literature/notes/LR130').glob('*.json'));assert len(notes)==4
prior=stamp(r['utc'])
for i,j in [(0,1),(2,3)]:
    c,n=[read(notes[k].relative_to(R).as_posix()) for k in [i,j]];assert c['args']==n['args'] and prior<stamp(c['utc'])<=stamp(n['utc'])<stamp(e['utc']);prior=stamp(n['utc'])
assert read(notes[0].relative_to(R).as_posix())['args']['open']==[dict(ref_id=r['url'])]
assert read(notes[2].relative_to(R).as_posix())['args']['click']==[dict(ref_id='turn65view0',id=125)]
for a in e['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
assert len(e['anchors'])==16 and e['opens_clicks']==2 and e['scope_closed']
assert e['P1']=='PASS_METADATA_IDENTITY_ONLY' and e['P2']=='PASS_LITERAL_ROUTE_ONLY_FETCH_INACCESSIBLE'
assert e['edition_number'] is None and e['scan_pages_metadata']==394 and e['loose_tables_metadata']==132 and e['metadata_not_verified_physical_collation'] and e['B_W_derived_representation_not_original_ink'] and not e['book_bytes_admitted']
x=read('data/metadata/LR130_exposure_log.json');assert not x['pristine_evaluation_claimed'] and not x['book_bytes_admitted'] and x['failed_route_not_retried']
assert all(x[k]==0 for k in ['searches','finds','ordinary_GETs','views','OCR_explicit_text_extraction','native_DCS_CATMuS_protected_body_reads','new_native_images'])
for tag in ['registration','evidence_freeze']:
    g=read('logs/storage_resume_2026_10_03/LR130_'+tag+'_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_PROVENANCE',P1=e['P1'],P2=e['P2'],checked_bindings=len(b),anchors=16,opens_clicks=2,scope_closed=True,producer_imports=False,external_peer_review=False,limits='Metadata/literal routes/count/anchor checks; failed managed PDF fetch, no original book/collation/rules or historical certification.')
with (R/'results/LR130/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(v))
