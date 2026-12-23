"""Independent source-byte, decoding and literal-span audit; no producer imports."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,re,html
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text(encoding='utf-8'))
reg=load('data/metadata/LR114_preregistration.json');freeze=load('data/metadata/LR114_document_read_freeze.json')
assert len(freeze['documents'])==3
raw=load('results/LR114/v1/acquisition_freeze.json')['records']
status=[]
for i,row in enumerate(freeze['documents']):
    p=root/row['path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
    doc=load(row['path']);body=(root/doc['source']).read_bytes()
    assert hashlib.sha256(body).hexdigest()==doc['sha256']==raw[i]['sha256']
    # Independently inspect ASCII declaration patterns and strict UTF8. No
    # alternate codec is tried for the rejected document.
    assert raw[i]['declared_charset'] is None
    assert not re.search(rb'charset\s*=',body,re.I)
    assert not re.search(rb'<\?xml[^>]*encoding\s*=',body,re.I)
    try:expected=body.decode('utf-8',errors='strict');ready=True
    except UnicodeDecodeError:ready=False
    assert ready==doc['decode_ready']==row['decode_ready'];status.append(ready)
    if ready:
        assert expected==doc['decoded']['text']
        assert expected.encode('utf-8')==body
        assert doc['decoded']['encoding']=='utf-8'
        # Link reconstruction uses regex rather than the producer's HTMLParser.
        hrefs=[html.unescape(m) for m in re.findall(r'<a\b[^>]*href="([^"]+)"',expected,re.I)]
        assert hrefs==doc['derived']['links']
        assert doc['derived']['source_execution'] is False
assert status==[True,False,True]
annotation=load('results/LR114/v1/annotation_freeze.json');assert len(annotation['claims'])==12
for row in annotation['claims']:
    text=load(row['source'])['decoded']['text']
    assert text[row['start']:row['end']]==row['literal']
    assert text.find(row['literal'])==row['start']
assert annotation['P1']=='NOT_READY_STRUCTURE_DOCUMENT_UNDECODED'
assert annotation['P2']==annotation['P3']=='NOT_READY'
assert annotation['no_productive_composition_rule_claim'] and annotation['no_word_or_image_entry_admitted']
for p,h in reg['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
audit=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P0='PASS',P1=annotation['P1'],
           P2='NOT_READY',P3='NOT_READY',GETs=3,entity_bytes=sum(r['bytes'] for r in raw),
           exact_entities_checked=3,strict_decodable_documents=2,undecoded_documents=1,
           literal_source_spans_checked=12,alternate_codec_attempts=0,linked_body_or_image_reads=0,
           author_coverage_counts_not_independent_measurements=True,
           no_productive_rule_or_native_inference=True,producer_helpers_imported=False,
           external_peer_review=False,partial_positives_preserved=True)
with (root/'results/LR114/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2);f.write('\n')
print(json.dumps(audit,indent=2))
