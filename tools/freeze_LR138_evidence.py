from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
ledger=json.loads((R/'literature/notes/LR138/call_and_selection_ledger.json').read_text())
paths=[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR138').glob('*.json')]+['results/LR138/v1/candidate_check.json','data/metadata/LR138_exposure_log.json']
v=dict(utc=datetime.now(timezone.utc).isoformat(),scope_closed=True,ledger=ledger,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'results/LR138/v1/evidence_freeze.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
print('LR138 manual records/exposure frozen before final record audit')
