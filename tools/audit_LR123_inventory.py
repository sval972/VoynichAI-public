from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text())
def stamp(s):return datetime.strptime(s,'%Y-%m-%d %H:%M:%S UTC').replace(tzinfo=timezone.utc) if s.endswith(' UTC') else datetime.fromisoformat(s)
reg=load('data/metadata/LR123_preregistration.json');ev=load('results/LR123/v1/evidence_freeze.json')
for p,h in dict(reg['bindings'],**ev['source_bindings']).items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
a=reg['Wattenbach_anchor'];assert load(a['source'])['result'][a['start']:a['end']]==a['literal']
for name,q in zip(['01_Johnen_discovery','02_Wattenbach_discovery'],reg['queries']):
    rec=load('literature/notes/LR123/'+name+'.json');assert rec['args']==dict(search_query=[q],response_length='long') and stamp(reg['utc'])<stamp(rec['utc'])
spec=[('03_Johnen_pointer_choice','04_Johnen_pointer_page'),('06_Johnen_SLUB_choice','07_Johnen_SLUB_record'),
 ('08_Johnen_UPenn_choice','09_Johnen_UPenn_record'),('10_Wattenbach_Google_choice','11_Wattenbach_Google_record'),
 ('12_Wattenbach_OpenLibrary_choice','13_Wattenbach_OpenLibrary_record'),('14_Wattenbach_archive_choice','15_Wattenbach_archive_item'),('16_Wattenbach_UPenn_choice','17_Wattenbach_UPenn_record')]
for number,(ch,op) in enumerate(spec,1):
    c=load('literature/notes/LR123/'+ch+'.json');o=load('literature/notes/LR123/'+op+'.json');s=load(c['source'])['result']
    assert c['before_request'] and c['action']==number and c['args']==o['args'] and stamp(c['utc'])<=stamp(o['utc'])
    assert c['source_excerpt'] in s
    if 'literal_URL' in c:assert c['literal_URL'] in s and c['args']['open']==[dict(ref_id=c['literal_URL'])]
    else:assert str(c['link_id'])+'†' in s and 'L'+str(c['source_line'])+':' in s and c['args']['click'][0]['id']==c['link_id']
find=load('literature/notes/LR123/05_Johnen_1911_find.json');assert find['find_action']==1 and find['args']==dict(find=[dict(ref_id='turn39view0',pattern='1911')],response_length='long')
assert len(list((root/'literature/notes/LR123').glob('*.json')))==17
for a in ev['anchors']:assert load(a['source'])['result'][a['start']:a['end']]==a['literal']
w=ev['targets']['Wattenbach1875'];j=ev['targets']['Johnen1911']
assert w['P1']=='PASS_BIBLIOGRAPHIC_RECORDS_ONLY' and w['P2']=='PASS_LITERAL_ARCHIVE_ITEM_LEAD' and w['printed_extent_claim']==569 and w['PDF_container_pages'] is None
assert w['literal_unvisited_archive_item'] in load('literature/notes/LR123/13_Wattenbach_OpenLibrary_record.json')['result']
assert j['P1']=='NOT_READY_NO_OPEN_PRIMARY_COPY_RECORD' and j['P2']=='NOT_READY_POINTERS_ONLY'
unc=load('logs/LR123_page_reference_uncertainty.json');assert unc['before_queries'] and not unc['raw_footnote_or_frozen_protocol_changed']
assert unc['P1_record_identity_uses_only']==['author','title','year','edition']
for tag in ['LR123_registration_v1','LR123_evidence_freeze_v1']:
    g=load('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
assert (ev['search_queries'],ev['managed_opens_clicks'],ev['finds'],ev['ordinary_GETs'],ev['views'])==(2,7,1,0,0)
r=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_PROVENANCE_SELECTION_AND_CAPS',targets=ev['targets'],
 search_queries=2,managed_opens_clicks=7,finds=1,ordinary_GETs=0,views=0,source_notes=17,exact_anchors=len(ev['anchors']),
 checked_frozen_bindings=len(reg['bindings'])+len(ev['source_bindings']),producer_imports=False,external_peer_review=False,
 shared_assumptions='Saved managed reader representation; catalogue claims not physical edition truth or independent copies',
 page_reference_uncertainty_preserved=True,no_native_or_protected_body=True,no_original_book_bytes_rules_or_translation=True,scope_closed=True)
with (root/'results/LR123/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(r))
