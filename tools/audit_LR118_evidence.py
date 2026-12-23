from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text(encoding='utf-8'))
reg=load('data/metadata/LR118_preregistration.json');e=load('results/LR118/v1/evidence_freeze.json')
for p,h in {**reg['bindings'],**e['source_bindings']}.items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
for i,expected in enumerate(reg['queries'],1):
    raw=load(f'literature/notes/LR118/0{i}_archive_query.json')
    assert raw['args']['search_query']==[expected] and set(raw['args'])=={'search_query','response_length'}
    assert raw['error'] is None and raw['result']=='Empty search results\nNo results were found for the provided queries'
for a in e['anchors']:assert load(a['source'])['result'][a['start']:a['end']]==a['literal']
assert e['queries']==2 and e['opens']==e['finds']==e['views']==0 and e['candidates']==[]
assert e['P1'].startswith('NOT_READY') and e['P2'].startswith('NOT_READY')
r=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS',P1=e['P1'],P2=e['P2'],P3=e['P3'],
       exact_queries=2,opens=0,source_anchors=2,producer_imports=False,scope_closed=True,
       no_new_source_body_or_image=True,no_native_or_protected_body=True,external_peer_review=False,
       limits='Recorded tool returns/caps only; no library availability or historical rule conclusion')
with (root/'results/LR118/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(r))
