from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E608_output_freeze.json')['bindings']);verify_bindings(load('data/metadata/E605_output_freeze.json')['bindings']);a=load('results/E605/v1/independent_native_dictionary_audit.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5']);assert Path('results/E605/retention_validation.json').exists();paths=['data/metadata/E605_output_freeze.json','results/E605/retention_validation.json','results/E605/v1/independent_native_dictionary_audit.json','results/E605/v1/models.json','results/E605/v1/questions.jsonl.gz','results/E605/v1/summary.json']+load('results/E605/v1/summary.json')['decision_paths'];p=Path('data/metadata/E608_delayed_reference_freeze.json');assert not p.exists();dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),after_E608_outputs_frozen_before_comparison=True,fixed_predeclared_same_question_status_rule=True,not_search_input=True,bindings={s:sha(s) for s in paths}));print(dict(status='DELAYED_REFERENCE_FROZEN',reference_questions=a['questions']))
