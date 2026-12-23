"""Register causal first-word state against exact common shared count law."""
import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1]
ps=['experiments/20261031_CYCLE9_ONSET_DECISION.md','experiments/E1140_CAUSAL_ONSET_PROTOCOL.md','tools/prepare_E1140.py','reports/RESEARCH_CYCLE8_SYNTHESIS_20261031.md','results/E1122/manifest.json','results/E1124/manifest.json','results/E1128/manifest.json','results/E1129/manifest.json','src/statistics/word_budget_sampling.py','src/statistics/eligible_line.py','src/statistics/productive_q_words.py','tools/E1124_inputs.py','tools/E1124_line_oracle.py','tools/E1128_count_oracle.py','tools/E1131_sampling_oracle.py','tools/E1133_inputs.py','src/statistics/wholeword_cache.py']
with (R/'data/metadata/E1140_preregistration.json').open('x',encoding='utf-8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),before_new_code_fit_scores=True,TRAIN_only=True,roles=['FIRST','BODY'],first_space_charged_to='FIRST',next_glyph_after_first_space_role='BODY',global_initial_and_lowerorder_backoff_unchanged=True,strength=20,common_count_law='EXACT E1129SHAREDWORD',max_words=64,new_role_fits_only_other_physical_folds=True,phase_seconds=900,audit_seconds=900,qualification_forecast_cap=750,output_cap_bytes=33554432,bindings={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in ps}),f,indent=2);f.write('\n')
print('E1140 registered before new rolefit/code/native scores')
