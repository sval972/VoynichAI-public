from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
paths=['tools/acquire_E754.py','tools/audit_E754_entity.py','tools/freeze_E754_implementation.py',
       'src/corpus/article_pdf_route.py','tests/test_article_pdf_route.py',
       'src/corpus/inert_html_document.py','src/corpus/http_entity_retention.py','src/corpus/retained_transfer.py',
       'logs/E754_route_fixture_frozen_result.json','data/metadata/E754_preregistration.json',
       'tools/run_with_storage_base_guard_v4.py']
test=json.loads((root/'logs/E754_route_fixture_frozen_result.json').read_text())
assert test['tool_result']['exit_code']==0 and 'Ran 20 tests' in test['tool_result']['output']
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_GET=True,sourcefree_tests=20,
       bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths})
with (root/'data/metadata/E754_code_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(frozen=len(paths),sourcefree_tests=20)))
