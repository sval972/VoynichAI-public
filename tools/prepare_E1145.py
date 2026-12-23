"""Register one distinct line-formation comparison before widths/new cohorts."""
import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
ps=['experiments/20261031_CYCLE10_WORD_WRAP_DECISION.md','experiments/E1145_WORD_WRAP_POSITION_PROTOCOL.md','tools/prepare_E1145.py','results/E1122/manifest.json','results/E1124/manifest.json','results/E1128/manifest.json','results/E1141/manifest.json','results/research_cycle9/manifest.json','data/metadata/E1131_qualification.json','src/statistics/word_budget_sampling.py','src/statistics/free_positional_adequacy.py','tools/E1131_sampling_oracle.py','tools/E1131_inputs.py','tools/E1137_io.py','tools/audit_E1141.py','tests/test_word_budget_sampling.py']
with (R/'data/metadata/E1145_preregistration.json').open('x',encoding='utf-8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),before_width_fit_and_native_cohorts=True,TRAIN_only=True,new_spelling_fit=False,models=['AMOUNT_CUT','WORD_WRAP'],Q='immutableGLOBALconditionalK1IIDwords',width='ceilFITmeanEVAlineplusspaces',selected_wrapped_lines_minwords=3,all_shortlines_preserved=True,phase_seconds=900,audit_seconds=900,qualification_forecast_cap=750,output_cap_bytes=134217728,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in ps}),f,indent=2);f.write('\n')
print('E1145 registered before widthfit/newcohorts; no query-length/firstword oracle')
