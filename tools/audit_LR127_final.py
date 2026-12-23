from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parents[1]
def read(p):return json.loads((root/p).read_text())
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s.replace(' UTC','+00:00'))
r=read('data/metadata/LR127_preregistration.json');e=read('results/LR127/v1/evidence_freeze.json')
b=dict(r['bindings']);b.update(e['bindings'])
for p,h in b.items():assert sha(p)==h,p
for a in r['leads']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
notes=sorted((root/'literature/notes/LR127').glob('*.json'));assert len(notes)==11
queries=[read(notes[i].relative_to(root).as_posix()) for i in [0,5]]
assert [n['args']['search_query'][0]['q'] for n in queries]==r['queries']
assert all(set(n['args'])=={'search_query','response_length'} for n in queries)
choices=[]
for i,j in [(1,2),(3,4),(6,7),(8,9)]:
    c=read(notes[i].relative_to(root).as_posix());n=read(notes[j].relative_to(root).as_posix())
    assert c['before_request'] and c['args']==n['args'] and set(c['args'])=={'open','response_length'}
    assert stamp(c['utc'])<=stamp(n['utc']);choices.append(c)
assert [c['action'] for c in choices]==[1,2,3,4]
assert [c['source_ref'] for c in choices]==['turn52search0','turn52search2','turn55search0','turn55search2']
assert stamp(queries[0]['utc'])<=stamp(choices[0]['utc'])<=stamp(choices[1]['utc'])<=stamp(queries[1]['utc'])<=stamp(choices[2]['utc'])<=stamp(choices[3]['utc'])
for a in e['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
assert len(e['anchors'])==13
m1=read('literature/notes/LR127/03_Mentz_record1.json')['result'];m2=read('literature/notes/LR127/05_Mentz_record2.json')['result']
assert all('P. 5464' in m and 'APF 8, 1927' in m for m in [m1,m2])
d=read('literature/notes/LR127/10_Milne_record2.json')['result']
assert 'Greek Shorthand Manuals' in d and 'H.J.M. Milne. London 1934' in d and 'Graeco-Roman Memoirs 24' in d
assert e['P1a']==e['P1b']=='PASS_METADATA_IDENTITY_ONLY'
assert e['P2a']==e['P2b']=='NOT_READY_WORK_FACSIMILE_ROUTE'
assert e['same_object_museum_records_not_independent'] and e['source_citation_not_repaired'] and e['source_year1929_vs_primary1927_unresolved']
assert e['searches']==2 and e['opens_clicks']==4 and all(e[k]==0 for k in ['finds','ordinary_GETs','views'])
assert not e['new_article_or_book_bytes_or_rules_admitted'] and e['scope_closed']
for tag in ['LR127_registration_v1','LR127_evidence_freeze_v1']:
    g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json')
    assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_PROVENANCE',
    P1a=e['P1a'],P1b=e['P1b'],P2a=e['P2a'],P2b=e['P2b'],checked_bindings=len(b),anchors=13,
    searches=2,opens_clicks=4,views=0,producer_imports=False,scope_closed=True,
    no_original_rule_or_native_or_protected_body=True,
    limits='Metadata citations/checklist only; failed BnF open not full source, no physical edition or historical certification, no external review')
with (root/'results/LR127/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(v))
