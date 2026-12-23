"""Register two-amount conditional recurrence science before new code/draws."""
import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
ps=['experiments/20261031_CYCLE8_AMOUNT_CONTENT_DECISION.md','experiments/E1139_AMOUNT_GIVEN_RECURRENCE_PROTOCOL.md','tools/prepare_E1139.py','results/E1122/manifest.json','results/E1124/manifest.json','results/E1126/manifest.json','reports/E1132_COUNT_GIVEN_RECURRENCE_REPORT.md','reports/E1136_GLYPH_COUNT_GIVEN_RECURRENCE_REPORT.md','reports/E1137_LOCAL_TRANSITION_RECURRENCE_REPORT.md','reports/E1138_PREFIX_GLYPH_TRANSFER_REPORT.md','tools/E1137_io.py','tools/E1124_inputs.py','tools/E1124_line_oracle.py','tools/E1126_collision_oracle.py','src/statistics/eligible_line.py','src/statistics/cross_line_collision.py']
with (R/'data/metadata/E1139_preregistration.json').open('x',encoding='utf-8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),before_new_code_draws=True,TRAIN_only=True,provided_N_and_K_only=True,complete_free_generation=False,newfit=False,max_glyphs=256,max_words=64,phase_seconds=900,audit_seconds=900,qualification_forecast_cap=750,output_cap_bytes=134217728,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in ps}),f,indent=2);f.write('\n')
print('E1139 registered before new N/K bridge implementation/native draws')
