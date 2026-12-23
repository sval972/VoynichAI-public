from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
ledger=json.loads((R/'literature/notes/LR141/call_and_selection_ledger.json').read_text())
paths=[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR141').glob('*.json')]+['results/LR141/v1/candidate_check.json','data/metadata/LR141_exposure_log.json']
v=dict(utc=datetime.now(timezone.utc).isoformat(),scope_closed=True,ledger=ledger,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'results/LR141/v1/evidence_freeze.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
print('LR141 manual records/exposure frozen before final record audit')
