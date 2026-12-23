from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
protocol='experiments/E825_WILLIS_LOCAL_CARRIER_GRAPH_PROTOCOL.md'
inputs=[f'results/E824/v1/observations/{i:02}_observation.json' for i in [29,30,32]]+['results/E824/v1/independent_audit.json','results/E824/report_artifact_manifest.json','data/metadata/E824_exposure_log.json']
x=dict(utc=datetime.now(timezone.utc).isoformat(),before_implementation_and_actual_comparison=True,source_inputs=inputs,known_source_informed=True,expected_assignments=27,expected_valid_trees=16,expected_invalid_graphs=11,expected_matching_chain=1,expected_star_parent_mismatches=2,no_new_raw_body_or_view=True,bindings={p:sha(p) for p in [protocol,'tools/prepare_E825_registration.py']+inputs})
with (R/'data/metadata/E825_preregistration.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
for name in ['EXPERIMENTS.md','HYPOTHESES.md','experiments/ROADMAP.md']:
 with (R/name).open('ab') as f:f.write(('\n## E825\n\nREGISTERED: source-record Armes local-carrier graph a->r->m->s (E82429/30/32) versus fixed root-star alternative.27finite parent assignments predict16rootedtrees/11invalid/1fully supplied chain; root-star2parent mismatches. Known development/graph-contract verification, not key search, physical strokes, native collision or universal rejection of root-relative methods. Separate implementations/qualification/freeze before actual records; no new views/protected exposure. [Protocol]('+('../' if name.startswith('experiments/') else '')+protocol+').\n').encode('utf8'))
print('E825 registered; no new graph implementation or source comparison.')
