from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parents[1]
def read(p):return json.loads((root/p).read_text())
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
r=read('data/metadata/LR126_preregistration.json');e=read('results/LR126/v1/evidence_freeze.json')
b=dict(r['bindings']);b.update(e['bindings'])
for p,h in b.items():assert sha(p)==h,p
quote=next(x for x in read(r['source'])['observations'] if x['id']=='15d')['literal']
assert quote==r['literal_citation']=='Archiv f. Papyruskunde. Bd. VIII (1929) S. 34 ff.'
paths=sorted((root/'literature/notes/LR126').glob('*.json'));assert len(paths)==4
for p,q in zip([paths[0],paths[2]],r['queries']):
    n=read(p.relative_to(root).as_posix());assert n['args']==dict(search_query=[dict(q=q)],response_length='long')
for p in [paths[1],paths[3]]:assert read(p.relative_to(root).as_posix())['opens']==0
for a in e['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
assert len(e['anchors'])==4 and e['searches']==2
assert all(e[k]==0 for k in ['opens_clicks','finds','ordinary_GETs','views'])
assert e['P1']=='NOT_READY_NO_NEW_PRIMARY_IDENTITY' and e['P2']=='NOT_READY'
assert e['derivative_candidate_year1927_page43_not_adopted'] and e['original_literal_year1929_page34_unchanged']
assert e['exact_article_title_and_primary_identity_unresolved'] and not e['original_rules_admitted']
assert e['incidental_search_snippets_documentary_development'] and e['scope_closed']
for tag in ['LR126_registration_v1','LR126_evidence_freeze_v1']:
    g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json')
    assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_PROVENANCE',P1=e['P1'],P2=e['P2'],
    checked_bindings=len(b),anchors=4,searches=2,opens_clicks=0,views=0,producer_imports=False,
    no_new_original_rules_or_native_or_protected_body=True,scope_closed=True,
    limits='Same saved search representations; not external review, source absence or citation correction')
with (root/'results/LR126/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(v))
