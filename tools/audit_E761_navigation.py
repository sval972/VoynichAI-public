from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text(encoding='utf-8'))
reg=load('data/metadata/E761_preregistration.json')
for p,h in reg['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
e=load('results/E760/v1/catalogue_link_evidence.json');notes='literature/notes/E761/'
spec=[('01_collection_choice','02_collection_open','http://bit.ly/CorpusDB',[63082,63153],'not accessible via this tool'),
 ('03_second_entry_choice','04_second_entry_open','https://digital.bodleian.ox.ac.uk/',[63176,63257],'Timeout fetching')]
for i,(c,o,url,span,error) in enumerate(spec):
    choice=load(notes+c+'.json');opened=load(notes+o+'.json')
    assert choice['before_request'] and choice['action']==i+1 and choice['source_span']==span
    assert choice['args']==opened['args']==dict(open=[dict(ref_id=url)],response_length='long')
    assert choice['utc']<=opened['utc'] and error in opened['result']
    assert any(a['href']==url and a['span']==span for a in e['rows'])
assert 'https://bit.ly/CorpusDB' in load(notes+'02_collection_open.json')['result']
assert len(list((root/notes).glob('*.json')))==4
r=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_PROVENANCE_CAPS',
 P1='NOT_READY_NO_COLLECTION_METADATA',P2='NOT_READY_NO_WITNESS_RECORD',P3='NOT_READY_NO_ITEM',P4='NOT_READY_NO_DIGITAL_LEAD',
 managed_opens=2,finds=0,search_engine_queries=0,ordinary_GETs=0,image_PDF_views=0,
 shortener_automatic_HTTPS_shown=True,shortener_destination_not_admitted=True,
 second_entry_timeout=True,no_retry_or_third_route=True,native_DCS_CATMuS_protected_body_reads=0,
 source_bindings_checked=len(reg['bindings']),producer_imports=False,external_peer_review=False,
 interpretation='Tool delivery failures, not source/manuscript absence or historical evidence',scope_closed=True)
out=root/'results/E761/v1';out.mkdir(parents=True,exist_ok=False)
with (out/'independent_audit.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(r))
