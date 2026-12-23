"""Register one generation comparison before sampler/native execution."""
import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
paths=['experiments/20261031_CYCLE7_CANDIDATE_DECISION.md','experiments/E1131_WORD_EXTENT_GENERATION_PROTOCOL.md','tools/prepare_E1131.py','results/E1122/manifest.json','results/E1124/manifest.json','results/E1126/manifest.json','results/E1128/manifest.json','results/E1129/manifest.json','src/statistics/latent_line_budgets.py','src/statistics/cross_line_collision.py','tools/E1124_inputs.py','tools/E1128_count_oracle.py','tools/E1124_line_oracle.py','tools/E1112_word_oracle.py','src/statistics/eligible_line.py']
with (R/'data/metadata/E1131_preregistration.json').open('x') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),before_new_sampler=True,TRAIN_derived_only=True,phase_seconds=900,audit_seconds=900,output_cap_bytes=134217728,qualification_forecast_cap=750,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths}),f,indent=2);f.write('\n')
print('E1131 registered before sampler/native')
