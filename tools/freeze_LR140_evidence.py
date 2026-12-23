from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
ledger=json.loads((R/'literature/notes/LR140/call_and_node_ledger.json').read_text())
paths=[p.relative_to(R).as_posix() for p in (R/'literature/notes/LR140').glob('*.json')]+[p.relative_to(R).as_posix() for p in (R/'results/LR140/v1').glob('node_check_*.json')]+['data/metadata/LR140_exposure_log.json']
out=dict(utc=datetime.now(timezone.utc).isoformat(),scope_closed=True,ledger=ledger,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths})
with (R/'results/LR140/v1/evidence_freeze.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print('LR140 actual returns/choices/manual metadata and exposure frozen before final audit')
