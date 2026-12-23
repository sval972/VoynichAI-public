from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parents[1]
paths=['tools/acquire_E753.py','tools/audit_E753_entity.py','tools/freeze_E753_implementation.py',
       'src/corpus/word_note_selector.py','tests/test_word_note_selector.py',
       'src/corpus/inert_html_document.py','src/corpus/http_entity_retention.py','src/corpus/retained_transfer.py',
       'logs/E753_selector_fixture_final_result.json','data/metadata/E753_preregistration.json',
       'tools/run_with_storage_base_guard_v4.py']
test=json.loads((root/'logs/E753_selector_fixture_final_result.json').read_text())
assert test['tool_result']['exit_code']==0 and 'Ran 19 tests' in test['tool_result']['output']
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_GET=True,selector_tests=19,
       bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths})
with (root/'data/metadata/E753_code_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(frozen=len(paths),selector_tests=19)))
