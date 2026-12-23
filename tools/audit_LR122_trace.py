from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text())
def stamp(s):return datetime.strptime(s,'%Y-%m-%d %H:%M:%S UTC').replace(tzinfo=timezone.utc) if s.endswith(' UTC') else datetime.fromisoformat(s)
r=load('data/metadata/LR122_preregistration.json');notes='literature/notes/LR122/'
for p,h in r['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
a=r['source_anchor'];assert load(a['source'])['result'][a['start']:a['end']]==a['literal']
records=[load(notes+n+'.json') for n in ['01_exact_book_search','02_institutional_book_search']]
for q,rec in zip(r['queries'],records):assert rec['args']==dict(search_query=[q],response_length='long') and stamp(r['utc'])<stamp(rec['utc'])
assert stamp(records[0]['utc'])<=stamp(records[1]['utc']) and 'No results were found' in records[0]['result']
urls=['https://www.mgh-bibliothek.de/dokumente/'+x+'.pdf' for x in ['a/a078725','a/a147733','b/b009995','a/a075527','b/b043391']]
assert all(u in records[1]['result'] for u in urls)
assert len(list((root/notes).glob('*.json')))==2
g=load('logs/storage_resume_2026_10_03/LR122_registration_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
out=root/'results/LR122/v1';out.mkdir(parents=True,exist_ok=False)
result=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_PROVENANCE_AND_CAPS',P1='NOT_READY_NO_1911_COPY_METADATA',P2='NOT_READY_NO_LITERAL_SOURCE_LEAD',
 search_queries=2,managed_opens=0,finds=0,ordinary_GETs=0,views=0,checked_bindings=len(r['bindings']),
 rejected_hits=[dict(url=u,reason='KNOWN_DISTINCT_1917_SHORT_WORK' if 'a147733' in u else 'CITATION_IN_OTHER_WORK_NOT_BOOK_COPY') for u in urls],
 producer_imports=False,external_peer_review=False,incidental_public_search_OCR_preserved=True,source_absence_claim=False,no_native_or_protected_body=True,scope_closed=True)
with (out/'independent_audit.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(result))
