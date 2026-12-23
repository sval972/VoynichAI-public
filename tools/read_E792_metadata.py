"""One post-audit reading of registered descriptive scalar fields; no requests."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text())
assert read('results/E792/v1/independent_audit.json')['status']=='PASS_SCOPED_DESCRIPTIVE_METADATA_RECORDS'
g=read('logs/storage_resume_2026_10_03/E792_independent_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
fields=['title','subjec','descri','relati','source','creato','contri','date','datazi','rights','dmrecord','find']
v=read('data/raw/external_methods/E792/00_entity.bin');out={k:v[k] for k in fields if k in v}
assert sum(len(x) for x in out.values() if type(x) is str)<10000
log=dict(utc=datetime.now(timezone.utc).isoformat(),after_terminal_independent_audit=True,fields_read=fields,source='data/raw/external_methods/E792/00_entity.bin',source_sha256=hashlib.sha256((R/'data/raw/external_methods/E792/00_entity.bin').read_bytes()).hexdigest(),full_selected_scalar_values_displayed_once=True,no_body_or_image=True,observer='Same agent, not an independent human',native_or_protected_body=False)
with (R/'results/E792/v1/manual_field_reading.json').open('x',encoding='utf8') as f:json.dump(log,f,indent=2);f.write('\n')
print(json.dumps(out,indent=2,ensure_ascii=True))
