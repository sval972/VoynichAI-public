from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parents[1]
q=json.loads((root/'results/E760/v1/metadata_fixture_result.json').read_text());assert q['success'] and q['tests']==8
paths=['src/corpus/catalogue_metadata.py','tests/test_catalogue_metadata.py','tools/qualify_E760_metadata.py',
       'tools/run_E760_catalogue_pipeline.py','tools/audit_E760_initial_entity.py','tools/freeze_E760_code.py',
       'src/corpus/inert_html_document.py','src/corpus/http_entity_retention.py','src/corpus/retained_transfer.py',
       'results/E760/v1/metadata_fixture_result.json','data/metadata/E760_preregistration.json',
       'tests/test_inert_html_document.py','logs/LR114_inert_document_tests.json','tools/run_with_storage_base_guard_v4.py']
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_GET=True,new_identity_fixtures=8,reused_decoder_fixtures=9,
       guarded_entrypoint='tools/run_E760_catalogue_pipeline.py; acquisition, entity audit and parse in same guarded parent',
       bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths})
with (root/'data/metadata/E760_code_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(frozen_paths=len(paths),new_fixtures=8,before_GET=True)))
