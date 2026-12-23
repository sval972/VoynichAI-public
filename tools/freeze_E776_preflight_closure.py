"""Freeze the failed pre-source stage; never manufacture a successful code freeze."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
assert not (R/'data/metadata/E776_code_freeze.json').exists() and not (R/'results/E776/v1/qualification.json').exists()
assert not (R/'results/E776/v1/manual_notes').exists() and not (R/'results/E776/v1/text').exists()
paths=['tools/E776_literal_policy.py','tools/E776_reference_checks.py','tools/qualify_E776_code.py','tools/freeze_E776_code.py','tools/freeze_E776_manual.py','tools/run_E776_text.py','tools/audit_E776_final.py','tools/inspect_E776_preflight_inventory.py','tools/freeze_E776_preflight_closure.py','tools/audit_E776_preflight_closure.py','results/E776/v1/preflight_inventory.json','results/E776/v1/qualification_paths/occupied.txt','logs/storage_resume_2026_10_03/E776_qualification_v1.log','logs/storage_resume_2026_10_03/E776_qualification_v1_guard.json','logs/storage_resume_2026_10_03/E776_preflight_inventory_v1.log','logs/storage_resume_2026_10_03/E776_preflight_inventory_v1_guard.json']
v=dict(utc=datetime.now(timezone.utc).isoformat(),failure_preserved_before_source_exposure=True,successful_qualification_or_code_freeze_claimed=False,bindings={p:sha(p) for p in paths})
with (R/'data/metadata/E776_preflight_close_freeze.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(dict(frozen_failure_paths=len(paths),source_views=0,text_extractions=0)))
