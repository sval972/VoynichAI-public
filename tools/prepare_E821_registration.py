from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
R=Path(__file__).resolve().parents[1]
protocol='experiments/E821_WILLIS_CONDITIONAL_PLACE_PROTOCOL.md'
inputs=['results/E820/v1/observations/14_observation.json','results/E820/v1/observations/15_observation.json','results/E820/v1/observations/position_decision.json','results/E820/v1/independent_audit.json','results/E820/report_artifact_manifest.json','data/metadata/E820_exposure_log.json']
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
v=dict(utc=datetime.now(timezone.utc).isoformat(),before_model_implementation_and_actual_comparison=True,inputs=inputs,expected_forward=12,expected_inverse=27,expected_unknown_class_ambiguous_sites=2,expected_ambiguous_original_cases=4,known_source_development=True,no_new_raw_body_view_native_or_network=True,bindings={p:sha(p) for p in [protocol,'tools/prepare_E821_registration.py']+inputs})
with (R/'data/metadata/E821_preregistration.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
for name in ['EXPERIMENTS.md','HYPOTHESES.md','experiments/ROADMAP.md']:
 p=R/name
 with p.open('ab') as f:f.write(('\n## E821\n\nREGISTERED: source-record-only conditional vowel-place map and inverse ambiguity under an explicit qualitative coarsening. Twelve class/place cases and 27 inverse queries; predict two ambiguous class-erased sites, retain all candidates. Known development, no physical coordinates, raw views, native trial or full encoder. [Protocol]('+('../' if name.startswith('experiments/') else '')+protocol+').\n').encode('utf8'))
print('E821 registered before new model implementation or comparison.')
