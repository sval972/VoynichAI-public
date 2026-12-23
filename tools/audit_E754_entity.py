from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys
root=Path(__file__).resolve().parents[1]
path=(root/sys.argv[1]).resolve();assert path.is_relative_to(root/'results/E754/v1')
r=json.loads(path.read_text());body=(root/r['body_path']).read_bytes() if r['body_path'] else None
ready=r.get('status')==200 and r.get('resolved_url')==r['url'] and r.get('stream',{}).get('termination')=='eof' and r['error'] is None
if body is not None:
    assert len(body)==r['bytes']==r['stream']['retained_bytes']<=r['byte_cap']
    assert hashlib.sha256(body).hexdigest()==r['sha256']==r['stream']['sha256']
    assert not r['stream']['unclassified_error_fragments_appended_to_entity']
else:ready=False
if r['kind']=='HTML':ready=ready and r.get('content_type') in ('text/html','text/plain')
else:ready=ready and bool(body and body.startswith(b'%PDF-') and b'%%EOF' in body[-2048:])
result=dict(utc=datetime.now(timezone.utc).isoformat(),integrity_checked=True,
            admission='PASS' if ready else 'NOT_READY',kind=r['kind'],url=r['url'],
            source_hash_verified=body is not None,before_metadata_or_PDF_parse=True,producer_imports=False)
with path.with_name(path.stem+'_audit.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(result))
