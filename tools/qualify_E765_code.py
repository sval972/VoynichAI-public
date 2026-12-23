from pathlib import Path
from datetime import datetime, timezone
import sys, json, hashlib, copy, ast
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from tools.E765_pdf_gate import ready_pdf
base = dict(status=200, url='https://example.invalid/source.pdf', resolved_url='https://example.invalid/source.pdf', content_type='application/pdf', error=None,
            stream=dict(complete=True, eof_seen=True, termination='eof', exception=None, automatic_retry=False, unclassified_error_fragments_appended_to_entity=False))
body = b'%PDF-1.4\n'
assert ready_pdf(base, body)
cases = 1
for key, value in [('status', 302), ('status', 403), ('resolved_url', 'https://example.invalid/other.pdf'), ('content_type', 'text/html'), ('error', 'failure')]:
    r = copy.deepcopy(base); r[key] = value
    assert not ready_pdf(r, body); cases += 1
for key, value in [('complete', False), ('eof_seen', False), ('termination', 'byte_cap'), ('exception', 'error'), ('automatic_retry', True), ('unclassified_error_fragments_appended_to_entity', True)]:
    r = copy.deepcopy(base); r['stream'][key] = value
    assert not ready_pdf(r, body); cases += 1
assert not ready_pdf(base, b'HTML')
cases += 1
paths = ['tools/E765_pdf_gate.py', 'tools/audit_E765_entity.py', 'tools/run_E765_pipeline.py', 'tools/audit_E765_final.py', 'tools/qualify_E765_code.py', 'tools/freeze_E765_code.py']
for p in paths: ast.parse((root / p).read_text(), filename=p)
for p, h in json.loads((root / 'data/metadata/E765_preregistration.json').read_text())['bindings'].items():
    assert hashlib.sha256((root / p).read_bytes()).hexdigest() == h, p
out = root / 'results/E765/v1'; out.mkdir(parents=True, exist_ok=False)
r = dict(utc=datetime.now(timezone.utc).isoformat(), status='PASS', source_free_cases=cases, syntax_checked=len(paths), before_GET=True,
         dummy_header_is_not_valid_container_claim=True, bindings={p: hashlib.sha256((root / p).read_bytes()).hexdigest() for p in paths})
with (out / 'qualification.json').open('x', encoding='utf-8') as f:
    json.dump(r, f, indent=2); f.write('\n')
print(json.dumps(r))
