"""Independent retained entity check before metadata/container parsing."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
mode=globals()['MODE'];assert mode in ['metadata','pdf']
def load(p):return json.loads((root/p).read_text())
r=load(f'results/E763/v1/admission/{mode}_entity.json');reg=load('data/metadata/E763_preregistration.json')
expected=reg['exact_metadata_URL'] if mode=='metadata' else load('results/E763/v1/admission/PDF_choice.json')['url']
assert r['url']==expected and r['GETs']==1 and r['mode']==mode
cap=2097152 if mode=='metadata' else 16777216;ready=False
if r['body_path']:
    b=(root/r['body_path']).read_bytes();assert len(b)==r['bytes']<=cap and hashlib.sha256(b).hexdigest()==r['sha256']
    if r['stream'] is not None:
        s=r['stream'];assert len(b)==s['retained_bytes'] and r['sha256']==s['sha256']
        assert hashlib.sha256((root/s['error_graph_path']).read_bytes()).hexdigest()==s['error_graph_sha256']
        assert not s['automatic_retry'] and not s['unclassified_error_fragments_appended_to_entity']
        types=['text/html','application/xhtml+xml'] if mode=='metadata' else ['application/pdf']
        ready=(r.get('status')==200 and r.get('resolved_url')==expected and r['error'] is None and s['complete'] and s['eof_seen']
               and s['termination']=='eof' and s['exception'] is None and r['content_type'] in types and (mode=='metadata' or b.startswith(b'%PDF-')))
assert ready==r['qualified']
result=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_RECORD_INTEGRITY',mode=mode,entity_admitted=ready,
 before_source_parsing=True,producer_imports=False,GET_attempts=1,retained_bytes=r.get('bytes',0),HTTP_status=r.get('status'))
with (root/f'results/E763/v1/admission/{mode}_entity_audit.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(result),flush=True)
