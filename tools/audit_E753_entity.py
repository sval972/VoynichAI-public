"""Independent per-entity gate before any E753 parse or image decoding."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
root=Path(__file__).resolve().parents[1]
receipt_path=(root/sys.argv[1]).resolve();assert receipt_path.is_relative_to(root/'results/E753/v1')
r=json.loads(receipt_path.read_text());body=(root/r['body_path']).read_bytes() if r['body_path'] else None
okay=r.get('status')==200 and r.get('resolved_url')==r['url'] and r.get('stream',{}).get('termination')=='eof' and r['error'] is None
if body is not None:
    assert len(body)==r['bytes']==r['stream']['retained_bytes']<=r['byte_cap']
    assert hashlib.sha256(body).hexdigest()==r['sha256']==r['stream']['sha256']
    assert not r['stream']['unclassified_error_fragments_appended_to_entity']
else:okay=False
if r['kind']=='HTML':okay=okay and r.get('content_type') in ['text/html','text/plain']
else:okay=okay and (body.startswith((b'GIF87a',b'GIF89a',b'\x89PNG\r\n\x1a\n',b'\xff\xd8\xff')) if body else False)
audit=dict(utc=datetime.now(timezone.utc).isoformat(),integrity_checked=True,
           admission='PASS' if okay else 'NOT_READY',kind=r['kind'],url=r['url'],
           independent_hash=True if body is not None else None,before_interpretation=True,
           producer_imports=False)
destination=receipt_path.with_name(receipt_path.stem+'_audit.json')
with destination.open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2);f.write('\n')
print(json.dumps(audit))
