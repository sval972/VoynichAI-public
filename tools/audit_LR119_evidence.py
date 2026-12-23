from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,re
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text())
reg=load('data/metadata/LR119_preregistration.json');e=load('results/LR119/v1/evidence_freeze.json')
for p,h in {**reg['bindings'],**e['source_bindings']}.items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
for i,q in enumerate(reg['queries'],1):
    raw=load(f'literature/notes/LR119/0{i}_oxford_query.json')
    assert raw['args']['search_query']==[q] and raw['error'] is None and set(raw['args'])=={'search_query','response_length'}
first=load('literature/notes/LR119/01_oxford_query.json')['result']
assert 'Annual Gift Lists' in first and 'The Pelican Record' in first
assert not re.search(r'\bMS\.?\s*233\b',first,re.I)
assert load('literature/notes/LR119/02_oxford_query.json')['result']=='Empty search results\nNo results were found for the provided queries'
assert e['queries']==2 and e['opens']==e['finds']==e['views']==0 and e['first_query_eligible']==0
for a in e['anchors']:assert load(a['source'])['result'][a['start']:a['end']]==a['literal']
assert len(e['anchors'])==3 and len(e['exclusions'])==2
r=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS',P1=e['P1'],P2=e['P2'],P3=e['P3'],
       queries=2,opens=0,anchors=3,wrong_source_results_retained=2,producer_imports=False,scope_closed=True,
       no_native_or_protected_body=True,no_image_or_original_treatise_read=True,external_peer_review=False,
       limit='Recorded search identity mismatch; no absence or global digitization claim')
with (root/'results/LR119/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(r))
