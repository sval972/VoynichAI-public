from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
ledger=json.loads((R/'literature/notes/LR139/failure_ledger_v2.json').read_text())
paths=[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR139').glob('*.json')]+['results/LR139/v1/displayed_host_diagnostic_v2.json','data/metadata/LR139_exposure_log_v2.json','tools/record_LR139_failure_v2.py','tools/freeze_LR139_failure_evidence_v2.py']
out=dict(utc=datetime.now(timezone.utc).isoformat(),scope_closed=True,ledger=ledger,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'results/LR139/v1/failure_evidence_freeze_v2.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print('LR139 additive failure evidence frozen; original planned ledger/checks unrun')
