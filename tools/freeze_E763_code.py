from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
q=json.loads((root/'results/E763/v1/scientific_qualification.json').read_text());assert q['status']=='PASS' and q['tests']==15
paths=['src/corpus/rose_literal_metadata.py','tests/test_rose_literal_metadata.py','tools/qualify_E763_metadata.py',
 'tools/run_E763_pipeline.py','tools/audit_E763_entity.py','tools/freeze_E763_code.py','data/metadata/E763_preregistration.json',
 'results/E763/v1/scientific_qualification.json','src/corpus/inert_html_document.py','src/corpus/http_entity_retention.py',
 'src/corpus/retained_transfer.py','tests/test_inert_html_document.py','logs/LR114_inert_document_tests.json','tools/run_with_storage_base_guard_v4.py']
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_GET=True,identity_fixtures=15,old_decoder_fixtures=9,old_decoder_tests_replayed=False,
 accepted_identity='title Ars Notaria/JSTOR; citation title/author full Rose/Hermes/1874 date/303/326, exact sets in frozen module; strict raw content unchanged',
 pipeline_guarded_stages=['supervised_acquisition','independent_entity_audit','inert_metadata_parse','conditional_PDF_container_parse'],
 bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths})
with (root/'data/metadata/E763_code_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(frozen=len(paths),before_GET=True)))
