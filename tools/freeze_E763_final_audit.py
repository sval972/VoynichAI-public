from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
paths=['tools/audit_E763_final.py','tools/freeze_E763_final_audit.py','data/metadata/E763_code_freeze.json']
assert not (root/'results/E763/v1/admission').exists()
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_GET=True,additional_independent_audit_freeze=True,
 bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths})
with (root/'data/metadata/E763_final_audit_code_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(final_audit_frozen=True,before_GET=True)))
