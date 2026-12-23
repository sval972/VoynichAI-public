from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='selection_code':paths=['tools/select_E749_case.py','tests/test_E749_case_selector.py','tools/freeze_E749_stages.py']
elif stage=='code':paths=['tools/run_E749_known.py','tools/run_E749_unknown.py','tools/gate_E749_known.py','src/statistics/unknown_key_junction.py','src/statistics/inverse_word_junction.py','src/statistics/relaxed_key_domains.py','src/statistics/boolean_path_key.py','src/statistics/pinned_sat_adapter_no_proof.py']
elif stage in ('known_output','unknown_output'):paths=[p.as_posix() for p in Path('results/E749/v1',stage.split('_')[0]).rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E749_boolean_control.py']
else:raise ValueError(stage)
p=Path('data/metadata/E749_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},before_reference_comparison=stage=='unknown_output'))
if stage=='code':
    safe=['data/processed/E749/search_input.json','results/E748/v1/backend_gate.json','data/metadata/E747_installation_freeze_v2.json']+[p for p in paths if p not in ('tools/run_E749_known.py','tools/gate_E749_known.py')]
    dump(Path('data/metadata/E749_worker_input_freeze.json'),dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in safe},no_reference_provider_or_source_container=True,expected_compiler_transition_sha256='e4af825d7e82dffb4ffdb13d831b507a9cd67d725a1f173501f137834e12ba84'))
