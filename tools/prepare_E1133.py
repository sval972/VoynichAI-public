"""Prospective proper fullgroup cache localization study registration."""
import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
paths=['experiments/20261031_CYCLE7_CACHE_DECISION.md','experiments/E1133_WHOLEWORD_CACHE_PROTOCOL.md','tools/prepare_E1133.py','results/E1122/manifest.json','results/E1124/manifest.json','results/E1128/manifest.json','results/E1129/manifest.json','results/E1131/manifest.json','results/E1132/manifest.json','src/statistics/word_budget_sampling.py','tools/E1131_sampling_oracle.py','tools/E1131_inputs.py','src/statistics/prequential_cache.py']
with (R/'data/metadata/E1133_preregistration.json').open('x') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),before_new_wordkernel_cache_code=True,proper_complete_group_laws=True,newfit=False,alpha=20,phase_seconds=900,audit_seconds=900,output_cap_bytes=33554432,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths}),f,indent=2);f.write('\n')
print('E1133 registered before new wordkernel/cache/native scoring')
