"""Independent retained entity/status audit, called before inert parsing."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text())
r=load('results/E760/v1/admission/entity_receipt.json');reg=load('data/metadata/E760_preregistration.json')
assert r['url']==reg['exact_initial_URL'] and r['GETs']==1
ready=False
if r['body_path']:
    b=(root/r['body_path']).read_bytes();s=r['stream']
    assert len(b)==r['bytes']==s['retained_bytes']<=2097152
    assert hashlib.sha256(b).hexdigest()==r['sha256']==s['sha256']
    assert hashlib.sha256((root/s['error_graph_path']).read_bytes()).hexdigest()==s['error_graph_sha256']
    assert not s['automatic_retry'] and not s['unclassified_error_fragments_appended_to_entity']
    ready=(r.get('status')==200 and r.get('resolved_url')==r['url'] and r['error'] is None
           and s['complete'] and s['eof_seen'] and s['termination']=='eof' and s['exception'] is None
           and r['content_type'] in ['text/html','application/xhtml+xml'])
assert ready==r['qualified']
result=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_RECORD_INTEGRITY',entity_admitted=ready,
            before_inert_parse=True,producer_imports=False,GET_attempts=1,retained_bytes=r.get('bytes',0),HTTP_status=r.get('status'))
with (root/'results/E760/v1/admission/entity_audit.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(result),flush=True)
