"""Independent retained byte/status audit, invoked before any PDF parser."""
from pathlib import Path
from datetime import datetime, timezone
import json, hashlib, sys
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from tools.E765_pdf_gate import ready_pdf
out = root / 'results/E771/v1/admission'
r = json.loads((out / 'entity_receipt.json').read_text())
reg = json.loads((root / 'data/metadata/E771_preregistration.json').read_text())
assert r['url'] == reg['exact_PDF_URL'] and r['GETs'] == 1
body = b''
if r['body_path']:
    body = (root / r['body_path']).read_bytes()
    assert len(body) == r['bytes'] <= 67108864
    assert hashlib.sha256(body).hexdigest() == r['sha256']
    if r['stream'] is not None:
        s = r['stream']
        assert s['retained_bytes'] == len(body) and s['sha256'] == r['sha256']
        assert hashlib.sha256((root / s['error_graph_path']).read_bytes()).hexdigest() == s['error_graph_sha256']
        assert not s['automatic_retry'] and not s['unclassified_error_fragments_appended_to_entity']
record = dict(utc=datetime.now(timezone.utc).isoformat(), status='PASS_RECORD_INTEGRITY',
              PDF_entity_ready=ready_pdf(r, body), retained_bytes=len(body), HTTP_status=r.get('status'),
              before_container_parse=True, network_producer_imports=False)
with (out / 'entity_audit.json').open('x', encoding='utf-8') as f:
    json.dump(record, f, indent=2); f.write('\n')
print(json.dumps(record))
