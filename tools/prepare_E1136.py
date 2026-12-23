"""Register one TRAINconditional-cut recurrence check before sampling code."""
import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
paths=['experiments/20261031_CYCLE8_CONDITIONAL_SEGMENTATION_DECISION.md','experiments/E1136_GLYPH_COUNT_GIVEN_RECURRENCE_PROTOCOL.md','tools/prepare_E1136.py','results/E1122/manifest.json','results/E1124/manifest.json','results/E1126/manifest.json','reports/E1132_COUNT_GIVEN_RECURRENCE_REPORT.md','src/statistics/cross_line_collision.py','tools/E1126_collision_oracle.py','tools/E1124_inputs.py','tools/E1124_line_oracle.py']
with (R/'data/metadata/E1136_preregistration.json').open('x') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),before_new_mask_sampler=True,provided_glyphs_and_word_counts=True,complete_free_generation=False,TRAIN_only=True,newfit=False,phase_seconds=900,audit_seconds=900,qualification_forecast_cap=750,output_cap_bytes=134217728,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths}),f,indent=2);f.write('\n')
print('E1136 registered before new conditional-mask sampler/native draws')
