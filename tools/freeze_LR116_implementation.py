from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parents[1]
paths=['tools/acquire_LR116.py','tools/audit_LR116_acquisition.py','tools/LR116_pdf_metadata.py',
       'tools/render_LR116_pages.py','tools/freeze_LR116_implementation.py','data/metadata/LR116_preregistration.json',
       'src/corpus/http_entity_retention.py','src/corpus/retained_transfer.py','tools/run_with_storage_base_guard_v4.py']
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_GET_and_views=True,analysis_model_changed=False,
       bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths})
with (root/'data/metadata/LR116_code_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(r,indent=2))
