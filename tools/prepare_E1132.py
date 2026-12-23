"""Register explicit provided-count diagnostic before new conditional cohorts."""
import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
paths=['experiments/20261031_CYCLE7_COUNT_GIVEN_DECISION.md','experiments/E1132_COUNT_GIVEN_RECURRENCE_PROTOCOL.md','tools/prepare_E1132.py','results/E1122/manifest.json','results/E1124/manifest.json','results/E1128/manifest.json','results/E1131/manifest.json','data/metadata/E1131_qualification.json','src/statistics/word_budget_sampling.py','tools/E1131_sampling_oracle.py','tools/E1131_inputs.py','src/statistics/cross_line_collision.py','tools/E1126_collision_oracle.py','tests/test_word_budget_sampling.py','src/statistics/shared_word_extent.py']
with (R/'data/metadata/E1132_preregistration.json').open('x') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),before_conditional_draws=True,provided_word_counts=True,complete_free_generation=False,phase_seconds=900,audit_seconds=900,output_cap_bytes=134217728,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in paths}),f,indent=2);f.write('\n')
print('E1132 registered: original counts explicitly supplied')
