"""Record-only preregistration; no source image or model execution."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text(encoding='utf8'));sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
protocol='experiments/E819_WILLIS_SYMBOLIC_CATEGORY_CONTROL_PROTOCOL.md'
inputs=['results/E817/v1/observations/97_observation.json','results/E818/v1/observations/98_observation.json','results/E818/v1/observations/table_decision.json','data/metadata/E818_exposure_log.json','results/E817/report_artifact_manifest.json','results/E818/report_artifact_manifest.json','results/E818/v1/independent_audit.json']
a=read('results/E818/v1/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE' and a['confidence_counts']=={'HIGH':71,'MEDIUM':5,'LOW':1,'UNREADABLE':0}
x=dict(utc=datetime.now(timezone.utc).isoformat(),before_model_implementation_and_actual_comparison=True,source_inputs=inputs,expected_valid_requests=70,expected_high_literal_outputs=64,expected_uncertain_abstentions=6,source_informed_known_development_not_blind=True,no_raw_source_or_view_or_native=True,bindings={p:sha(p) for p in [protocol,'tools/prepare_E819_registration.py']+inputs})
with (R/'data/metadata/E819_preregistration.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
for path in ['EXPERIMENTS.md','HYPOTHESES.md','experiments/ROADMAP.md']:
    f=R/path;s=f.read_text(encoding='utf8');s+='\n## E819\n\nREGISTERED before modelimplementation/comparison:restricted symbolic fourth-rule selectors7planetsx2marktypesx5ordinalplaces=70known-development cases; predict64HIGHexactliteral outputs/6uncertaincellabstentions from E817rule97/E818table98. Separate implementations/sourcefreefullstage controls beforefreeze, no rawsource/view/native/language/fullphysicalencoder. Allsourceuncertainty/provisionalstrings retained/refused; no fitting or genericwrongkeysearch. [Protocol]('+('../' if path.startswith('experiments/') else '')+protocol+').\n';f.write_bytes(s.encode('utf8'))
print('Registered E819 record-only known-source control; no model run.')
