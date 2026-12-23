from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text(encoding='utf-8'))
def stamp(s):
    return datetime.strptime(s,'%Y-%m-%d %H:%M:%S UTC').replace(tzinfo=timezone.utc) if s.endswith(' UTC') else datetime.fromisoformat(s)
r=load('data/metadata/LR120_preregistration.json')
for p,h in r['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
a=r['source_anchor'];s=load(a['source'])['result'];assert s[a['start']:a['end']]==a['literal']
notes='literature/notes/LR120/'
for name,q in zip(['01_exact_article_search','02_volume_search'],r['queries']):
    rec=load(notes+name+'.json');assert rec['args']==dict(search_query=[q],response_length='long') and stamp(r['utc'])<stamp(rec['utc'])
article=load(notes+'01_exact_article_search.json');choice=load(notes+'03_article_choice.json');opened=load(notes+'04_article_metadata.json')
assert choice['before_request'] and choice['action']==1 and choice['args']==opened['args']
assert choice['args']['open']==[dict(ref_id='https://www.jstor.org/stable/4471313')]
assert choice['literal_URL'] in article['result'] and choice['source_literal'] in article['result']
assert stamp(choice['utc'])<=stamp(opened['utc']) and choice['source']=='literature/notes/LR120/01_exact_article_search.json'
anchors=[]
for literal in ['L4: Ars Notaria','L6: Valentin Rose','L8: Hermes, 8. Bd., H. 3 (1874), pp. 303-326 (24 pages)',
                'L38: This item is openly available as part of an Open JSTOR Collection.']:
    i=opened['result'].index(literal);anchors.append(dict(source=notes+'04_article_metadata.json',start=i,end=i+len(literal),literal=literal))
assert len(list((root/notes).glob('*.json')))==4
deviation=load('logs/LR120_registration_guard_deviation.json')
assert deviation['contemporaneous_guard'] is None and deviation['P0_protocol_guard_completeness']=='PARTIAL_REGISTRATION_EXTRACTION_GUARD_OMISSION'
assert load('results/LR120/v1/prospective_anchor_check.json')['source_anchor_exact']
g=load('logs/storage_resume_2026_10_03/LR120_anchor_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_ARTIFACT_INTEGRITY_WITH_PROTOCOL_DEVIATION',
 P0='PARTIAL_REGISTRATION_EXTRACTION_GUARD_OMISSION',P1='PASS_EXACT_ARTICLE_METADATA',P2='NOT_READY_NO_LITERAL_SCAN_PDF_ROUTE',
 search_queries=2,managed_opens=1,finds=0,ordinary_GETs=0,image_PDF_views=0,
 checked_bindings=len(r['bindings']),anchors=anchors,article_extent='Hermes8(3),1874,303–326,24pages',
 whole_volume_record_admitted=False,availability_statement_not_byte_admission=True,original_rules_or_attribution_admitted=False,
 producer_imports=False,registration_guard_omission_preserved=True,external_peer_review=False,
 no_native_DCS_CATMuS_holdout_body=True,scope_closed=True)
with (root/'results/LR120/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(out,f,indent=2);f.write('\n')
print(json.dumps(out))
