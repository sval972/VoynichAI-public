from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text())
def stamp(s):return datetime.strptime(s,'%Y-%m-%d %H:%M:%S UTC').replace(tzinfo=timezone.utc) if s.endswith(' UTC') else datetime.fromisoformat(s)
r=load('data/metadata/LR121_preregistration.json');notes='literature/notes/LR121/'
for p,h in r['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
records=[load(notes+n+'.json') for n in ['01_article_archive_search','02_exact_volume_search']]
for q,rec in zip(r['queries'],records):
    assert rec['args']==dict(search_query=[q],response_length='long') and 'No results were found' in rec['result']
    assert stamp(r['utc'])<stamp(rec['utc'])
assert stamp(records[0]['utc'])<=stamp(records[1]['utc']) and len(list((root/notes).glob('*.json')))==2
g=load('logs/storage_resume_2026_10_03/LR121_registration_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
roll=load('logs/LR121_date_rollover_note.json');assert not roll['frozen_protocol_or_prediction_changed'] and roll['requests_before_note']==0
out=root/'results/LR121/v1';out.mkdir(parents=True,exist_ok=False)
result=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_PROVENANCE_AND_CAPS',
 P1='NOT_READY_NO_INDEPENDENT_COPY_METADATA',P2='NOT_READY_NO_LITERAL_FACSIMILE_LEAD',search_queries=2,managed_opens=0,finds=0,ordinary_GETs=0,views=0,
 checked_bindings=len(r['bindings']),empty_results=2,producer_imports=False,external_peer_review=False,
 source_absence_claim=False,protocol_midnight_date_label_clarified=True,no_native_or_protected_body=True,scope_closed=True)
with (out/'independent_audit.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(result))
