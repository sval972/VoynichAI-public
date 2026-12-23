from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import urlsplit
import hashlib,json,re
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text(encoding='utf-8'))
reg=load('data/metadata/LR117_preregistration.json');e=load('results/LR117/v1/evidence_freeze.json')
for p,h in {**reg['bindings'],**e['source_bindings']}.items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
search=load('literature/notes/LR117/01_institution_queries.json');opened=load('literature/notes/LR117/02_first_holding_record.json')
assert search['args']['search_query']==reg['queries'] and len(reg['queries'])==2
assert set(search['args'])=={'search_query','response_length'} and set(opened['args'])=={'open','response_length'}
assert len(opened['args']['open'])==1
target=opened['args']['open'][0]['ref_id']
assert urlsplit(target).hostname=='digital.slub-dresden.de' and 'katadestl_367940701' in target
assert search['result'].index(target)<search['result'].index('Brsfded_39946221X-19130421')
assert 'Mentz, Arthur:' in search['result'] and 'Dresden 1912. 61 S. Aus:' in search['result']
assert 'Content type: text/html' in opened['result'] and 'Making sure you' in opened['result'] and 'Anubis' in opened['result']
assert e['queries']==2 and e['opens']==1 and e['finds']==e['views']==0 and e['managed_calls']==2
assert e['no_followup_route'] and e['no_challenge_interaction']
for a in e['anchors']:
    text=load(a['source'])['result'];assert text[a['start']:a['end']]==a['literal'] and text.count(a['literal'])==1
assert len(e['anchors'])==4 and e['P1'].startswith('NOT_READY') and e['P2'].startswith('NOT_READY')
assert e['P3']=='UNRESOLVED_57_OR_67'
r=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS',P1=e['P1'],P2=e['P2'],P3=e['P3'],
       queries=2,opens=1,anchors=4,views=0,producer_imports=False,scope_closed=True,
       source_limit='Search-rendered holding61pages is a lead; opened record challenged and is not admitted',
       no_native_or_protected_body=True,external_peer_review=False)
with (root/'results/LR117/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(r))
