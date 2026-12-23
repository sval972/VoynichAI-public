from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
tests=json.loads((root/'logs/LR114_inert_document_tests.json').read_text());assert tests['tests']==9 and tests['exit_code']==0 and tests['result']=='OK'
paths=['tools/acquire_E759_metadata01.py','tools/audit_E759_metadata01_entity.py','tools/read_E759_metadata01.py','tools/freeze_E759_metadata01_code.py',
       'data/metadata/E759_metadata01_request_freeze.json','src/corpus/http_entity_retention.py','src/corpus/retained_transfer.py',
       'src/corpus/inert_html_document.py','tests/test_inert_html_document.py','logs/LR114_inert_document_tests.json',
       'literature/notes/E759/05_special_page.json','literature/notes/E759/07_catalogue_page.json']
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_ordinary_GET=True,qualified_decoder_unchanged=True,existing_source_free_fixtures=9,
       reason='Exact successful Special Collections source metadata href inventory; failed catalogue not retried',
       bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths})
with (root/'data/metadata/E759_metadata01_code_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(frozen_paths=len(paths),before_GET=True,decoder_fixtures_reused=9)))
