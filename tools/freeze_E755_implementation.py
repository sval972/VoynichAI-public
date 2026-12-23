from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parents[1]
paths=['tools/acquire_E755.py','tools/audit_E755_acquisition.py','tools/E755_pdf_metadata.py',
       'tools/render_E755_identity.py','tools/freeze_E755_implementation.py',
       'src/corpus/http_entity_retention.py','src/corpus/retained_transfer.py',
       'data/metadata/E755_preregistration.json','tools/run_with_storage_base_guard_v4.py']
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_GET_and_views=True,new_analysis_model=False,
       qualified_adapter_unchanged=True,bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths})
with (root/'data/metadata/E755_code_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(r,indent=2))
