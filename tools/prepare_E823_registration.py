from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
protocol='experiments/E823_WILLIS_UI_CONTEXT_CERTIFICATE_PROTOCOL.md'
inputs=['results/E822/v1/observations/25_observation.json','results/E822/v1/independent_audit.json','results/E822/report_artifact_manifest.json','data/metadata/E822_exposure_log.json']
x=dict(utc=datetime.now(timezone.utc).isoformat(),before_implementation_or_actual_comparison=True,source_inputs=inputs,known_source_informed_not_blind=True,expected_cases=4,expected_distinct_input_keys=1,expected_distinct_required_outputs=2,expected_constant_scores=dict(u=2,i=2,other=0),no_new_raw_body_or_source_view=True,bindings={p:sha(p) for p in [protocol,'tools/prepare_E823_registration.py']+inputs})
with (R/'data/metadata/E823_preregistration.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
for name in ['EXPERIMENTS.md','HYPOTHESES.md','experiments/ROADMAP.md']:
 with (R/name).open('ab') as f:f.write(('\n## E823\n\nREGISTERED: source-bound certificate for E822PDF25 ui examples suite/fruite(u) versus Build/guile(i). One literal cluster/two required values predicts no deterministic cluster-only value satisfies all4; constantsu/i each2of4, other0. Known supplied pronunciation premises, not blind prediction/native reading/global solver claim. Separate implementations, qualification and freeze before actual comparison; no new raw views or protected bodies. [Protocol]('+('../' if name.startswith('experiments/') else '')+protocol+').\n').encode('utf8'))
print('E823 registered before new implementation and comparison.')
