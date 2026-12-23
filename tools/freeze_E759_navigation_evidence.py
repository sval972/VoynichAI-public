from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text())
anchors=[]
for source,literal,scope in [
    ('literature/notes/E759/01_homepage.json','Home | Corpus Christi College Oxford','Institutional entry point, not witness record'),
    ('literature/notes/E759/03_library_page.json','all access to the collections will remain extremely limited until August 2027','Physical-access notice, not digital absence'),
    ('literature/notes/E759/05_special_page.json','Catalogues and Special Collections','Catalogue gateway pointer'),
    ('literature/notes/E759/07_catalogue_page.json','UnexpectedStatusCode','Managed reader failure; no HTTP status established')]:
    text=load(source)['result'];positions=[];offset=0
    while (i:=text.find(literal,offset))!=-1:positions.append(i);offset=i+len(literal)
    assert positions,(source,literal)
    start=positions[0];anchors.append(dict(source=source,start=start,end=start+len(literal),literal=literal,occurrences=len(positions),scope=scope))
inventory=load('results/E759/v1/metadata01_inert_inventory.json');links=load('results/E759/v1/catalogue_link_evidence.json')
assert inventory['identity_qualified'] and links['system_paths']==[]
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_report=True,managed_opens_clicks=4,finds=0,search_queries=0,
       ordinary_GET_attempts=1,retained_entity_bytes=76504,views=0,
       P0='PARTIAL_PROTOCOL_REQUIREMENT_NOT_MET_PARSE_GUARD_OMISSION',artifact_integrity='PENDING_FINAL_AUDIT',
       P1='NOT_READY_NO_WITNESS_RECORD',P2='NOT_READY_NO_ITEM',P3='NOT_READY_NO_DIGITAL_WITNESS_ROUTE',
       gateway_metadata_admitted=True,failed_catalogue_managed_URL_retried=False,
       raw_gateway_confirms_failed_href=True,unvisited_permitted_catalogue_alternative_found=False,
       missing_contemporaneous_parse_guard=True,retrospective_storage_events=load('results/E759/v1/parse_interval_storage_check.json')['storage_events'],
       anchors=anchors,source_bindings={p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (root/'literature/notes/E759').glob('*.json')},
       interpretation='Institution/gateway qualified only; no manuscript identity, digitization absence, inventor or rule claim')
with (root/'results/E759/v1/navigation_evidence_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(anchors=len(anchors),opens=4,GETs=1,P0=r['P0'])))
