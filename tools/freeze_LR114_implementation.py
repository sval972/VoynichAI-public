from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parents[1]
paths=['tools/acquire_LR114.py','tools/freeze_LR114_implementation.py',
       'src/corpus/inert_html_document.py','tests/test_inert_html_document.py',
       'data/metadata/LR114_preregistration.json','tools/run_with_storage_base_guard_v4.py']
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_GET=True,
       bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths})
with (root/'data/metadata/LR114_code_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(frozen=len(paths))))
