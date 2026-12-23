from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
assert not (R/'results/LR139/v1/displayed_host_diagnostic_v2.json').exists()
assert not list((R/'literature/notes/LR139').glob('*_child_intent.json'))
paths=['experiments/LR139_DOMAIN_DISPLAY_FAILURE_ADDENDUM_V2.md','tools/diagnose_LR139_displayed_host_v2.py','tools/audit_LR139_additive_v2.py','tools/freeze_LR139_failure_addendum_v2.py','literature/notes/LR139/01_initial_return.json','literature/notes/LR139/01_initial_intent.json','data/metadata/LR139_code_freeze.json']
out=dict(utc=datetime.now(timezone.utc).isoformat(),post_initial_source=True,before_diagnostic_and_final_evidence_annotation=True,no_additional_source_actions_authorized=True,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'data/metadata/LR139_failure_addendum_freeze_v2.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print('LR139 additive failure diagnostic/checker frozen after initial return and before diagnostic execution; not original protocol repair')
