"""Register local-composition conditional science before new implementation."""
import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
paths=['experiments/20261031_CYCLE8_LOCAL_CONTENT_DECISION.md','experiments/E1137_BOUNDED_METHOD_REVIEW.md','experiments/E1137_LOCAL_TRANSITION_RECURRENCE_PROTOCOL.md','data/metadata/E1137_ushuffle_source_history.json','data/metadata/E1137_ushuffle_web_return.json','tools/prepare_E1137.py','results/E1122/manifest.json','results/E1124/manifest.json','results/E1126/manifest.json','results/E1136/manifest.json','reports/E1136_GLYPH_COUNT_GIVEN_RECURRENCE_REPORT.md','tools/E1124_inputs.py','tools/E1124_line_oracle.py','tools/E1136_inputs.py','tools/E1126_collision_oracle.py','src/statistics/cross_line_collision.py']
with (R/'data/metadata/E1137_preregistration.json').open('x',encoding='utf-8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),before_new_sampler=True,TRAIN_only=True,conditional_local_composition=True,complete_free_generation=False,newfit=False,phase_seconds=900,audit_seconds=900,output_cap_bytes=134217728,qualification_forecast_cap=750,method_open_budget_used=1,method_remaining_opens=0,method_scope_closed=True,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths}),f,indent=2);f.write('\n')
print('E1137 registered before new Euler sampler/native support/effects')
