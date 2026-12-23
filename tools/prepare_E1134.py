"""Register one derived-TRAIN cross-line placement contrast prospectively."""
import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
paths=['experiments/20261031_CYCLE7_POSITION_DECISION.md','experiments/E1134_CROSSLINE_ORDINAL_PROTOCOL.md','tools/prepare_E1134.py','results/E1122/manifest.json','results/E1108/manifest.json','results/E1133/manifest.json','src/statistics/literal_pair_allocation.py','data/metadata/folio_split.json']
with (R/'data/metadata/E1134_preregistration.json').open('x') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),before_new_ordinalpairs_support_effects=True,derived_TRAIN_only=True,phase_seconds=900,audit_seconds=900,output_cap_bytes=134217728,allocations=999,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths}),f,indent=2);f.write('\n')
print('E1134 registered before ordinalpair/support/effect computation')
