from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parents[1]
paths=['tools/acquire_LR113.py','tools/audit_LR113_acquisition.py','tools/freeze_LR113_implementation.py',
       'data/metadata/LR113_preregistration.json','tools/run_with_storage_base_guard_v4.py']
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_GET=True,
       bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths})
with (root/'data/metadata/LR113_code_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(frozen=len(paths))))
