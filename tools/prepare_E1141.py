"""Register fresh free positional predictions; oldcohorts androlegrid stayclosed."""
import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
ps=['experiments/20261031_CYCLE9_POSITIONAL_ADEQUACY_DECISION.md','experiments/E1141_FREE_POSITIONAL_ADEQUACY_PROTOCOL.md','tools/prepare_E1141.py','experiments/E002_line_position_protocol.md','reports/E960_E002_RECORDED_CODE_IDENTITY_REPORT.md','reports/E1140_CAUSAL_ONSET_REPORT.md','results/E1122/manifest.json','results/E1124/manifest.json','results/E1128/manifest.json','data/metadata/E1131_qualification.json','src/statistics/word_budget_sampling.py','tools/E1131_sampling_oracle.py','tools/E1131_inputs.py','tools/E1128_count_oracle.py','tools/E1124_line_oracle.py','tools/E1137_io.py','tests/test_word_budget_sampling.py']
with (R/'data/metadata/E1141_preregistration.json').open('x',encoding='utf-8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),before_new_cohorts_observed_statistics=True,TRAIN_only=True,newfit=False,complete_free_generation=True,models=['BASE','SYM'],primary='equalgroup first minus withinline interior length',margin=.10,old_generated_cohort_body_reads_authorized=False,phase_seconds=900,audit_seconds=900,qualification_forecast_cap=750,output_cap_bytes=134217728,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in ps}),f,indent=2);f.write('\n')
print('E1141 registered before fresh positionalcohorts/observedstatistics')
