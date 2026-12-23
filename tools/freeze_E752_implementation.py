from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parents[1]
paths=['tools/acquire_E752.py','tools/audit_E752_acquisition.py','tools/render_E752_pages.py',
       'tools/freeze_E752_implementation.py','data/metadata/E752_preregistration.json',
       'src/corpus/http_entity_retention.py','src/corpus/retained_transfer.py',
       'tools/run_with_storage_base_guard_v4.py']
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_GET=True,
       bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths})
with (root/'data/metadata/E752_code_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(r,indent=2))
