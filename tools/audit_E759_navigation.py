"""Separate provenance/bytes/link inventory audit, retaining guard deviation."""
from pathlib import Path
from datetime import datetime,timezone
from html.parser import HTMLParser
from urllib.parse import urljoin
import json,hashlib
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
checked={}
for name in ['E759_preregistration.json','E759_metadata01_code_freeze.json']:
    for p,h in load('data/metadata/'+name)['bindings'].items():assert sha(p)==h,p;checked[p]=h
e=load('results/E759/v1/navigation_evidence_freeze.json')
for p,h in e['source_bindings'].items():assert sha(p)==h,p;checked[p]=h
pages=['01_homepage','03_library_page','05_special_page','07_catalogue_page']
for i,name in enumerate(pages):
    r=load('literature/notes/E759/'+name+'.json');assert set(r['args']) in [{'open','response_length'},{'click','response_length'}]
    assert len(r['args'].get('open',r['args'].get('click')))==1
for name,source_page,target_page,expected_id in [('02_library_choice','01_homepage','03_library_page',95),('04_special_choice','03_library_page','05_special_page',98),('06_catalogue_choice','05_special_page','07_catalogue_page',128)]:
    choice=load('literature/notes/E759/'+name+'.json');source=load('literature/notes/E759/'+source_page+'.json');target=load('literature/notes/E759/'+target_page+'.json')
    assert choice['before_request'] and choice['args']==target['args'] and choice['args']['click'][0]['id']==expected_id
    assert choice['source']=='literature/notes/E759/'+source_page+'.json' and choice['literal'] in source['result'] and choice['source_line']+':' in source['result']
assert 'UnexpectedStatusCode' in load('literature/notes/E759/07_catalogue_page.json')['result']
rec=load('results/E759/v1/metadata01_receipt.json');entity=(root/rec['body_path']).read_bytes()
assert rec['GETs']==1 and rec['status']==200 and rec['resolved_url']==rec['url']
assert len(entity)==rec['bytes']==rec['stream']['retained_bytes']==76504
assert sha(rec['body_path'])==rec['sha256']==rec['stream']['sha256']
assert rec['stream']['complete'] and rec['stream']['eof_seen'] and rec['stream']['termination']=='eof'
assert not rec['stream']['automatic_retry'] and not rec['stream']['unclassified_error_fragments_appended_to_entity']
inv=load('results/E759/v1/metadata01_inert_inventory.json');text=entity.decode('utf-8',errors='strict')
assert text==inv['decoded']['text'] and text.encode('utf-8')==entity and inv['identity_qualified']
assert inv['title']=='Special and Historic Collections | Corpus Christi College Oxford'
class Links(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.items=[]
    def handle_starttag(self,t,a):
        if t=='a':
            attrs=dict(a)
            if 'href' in attrs:self.items.append(attrs['href'])
p=Links();p.feed(text);p.close();assert p.items==inv['derived']['links']
evidence=load('results/E759/v1/catalogue_link_evidence.json');assert evidence['source_sha256']==rec['sha256']
assert p.items.count(evidence['catalogue_href'])==len(evidence['anchors'])==2 and evidence['system_paths']==[]
for a in evidence['anchors']:assert text[a['start']:a['end']]==a['literal'] and a['attributes']['href']==evidence['catalogue_href']
failed=urljoin(rec['url'],evidence['catalogue_href'])
assert failed in load('literature/notes/E759/07_catalogue_page.json')['result'] and rec['url']!=failed
deviation=load('results/E759/v1/parse_guard_deviation.json');health=load('results/E759/v1/parse_interval_storage_check.json')
assert deviation['contemporaneous_inert_parse_storage_guard'] is None and deviation['P0_protocol_completeness']=='PARTIAL_NOT_MET'
assert health['query_returncode']==0 and health['storage_events']==[] and health['retrospective_only'] and health['protocol_deviation_not_repaired_by_later_check']
for tag in ['E759_metadata01_v1','E759_parse_interval_check_v1','E759_link_evidence_v1']:
    g=load('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and g['stop_reason'] is None
for a in e['anchors']:assert load(a['source'])['result'][a['start']:a['end']]==a['literal']
assert e['managed_opens_clicks']==4 and e['ordinary_GET_attempts']==1 and e['views']==e['finds']==e['search_queries']==0
r=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_ARTIFACT_INTEGRITY_WITH_PROTOCOL_DEVIATION',
       P0=e['P0'],P1=e['P1'],P2=e['P2'],P3=e['P3'],checked_bindings=len(checked),source_anchors=len(e['anchors']),
       managed_opens_clicks=4,ordinary_GETs=1,entity_bytes=76504,failed_catalogue_not_retried=True,
       missing_parse_guard_preserved=True,retrospective_storage_events=0,producer_imports=False,
       shared_assumptions='Standard-library HTMLParser; checks records/source metadata, not external historical truth',
       no_native_or_protected_body=True,views=0,external_peer_review=False,scope_closed=True)
with (root/'results/E759/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(r))
