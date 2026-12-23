from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.E768_independent_entity_policy import entity_ready
out=root/'results/E768/v1/admission'
r=json.loads((out/'entity_receipt.json').read_text());reg=json.loads((root/'data/metadata/E768_preregistration.json').read_text())
assert r['url']==reg['exact_metadata_URL'] and r['GETs']==1
retained=0
if r['body_path']:
    body=(root/r['body_path']).read_bytes();retained=len(body)
    assert retained==r['bytes']<=8388608 and hashlib.sha256(body).hexdigest()==r['sha256']
    t=r['stream']
    if t is not None:
        assert retained==t['retained_bytes'] and t['sha256']==r['sha256']
        assert hashlib.sha256((root/t['error_graph_path']).read_bytes()).hexdigest()==t['error_graph_sha256']
        assert not t['automatic_retry'] and not t['unclassified_error_fragments_appended_to_entity']
        if t['expected_length'] is not None and t['complete']:assert retained==t['expected_length']
result=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_RECORD_INTEGRITY',
    HTML_transport_ready=entity_ready(r),retained_bytes=retained,HTTP_status=r.get('status'),before_decode_or_parse=True,producer_imports=False)
with (out/'entity_audit.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(result))
