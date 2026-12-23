from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
stage=sys.argv[1]
if stage=='code':paths=['src/statistics/unknown_key_junction.py','src/statistics/inverse_word_junction.py','tests/test_unknown_key_junction.py','tools/E735_worker_common.py','tools/run_E735_known.py','tools/run_E735_unknown.py','tools/qualify_E735_key_solver.py','tools/freeze_E735_stages.py']
elif stage in ('known_output','unknown_output'):paths=[p.as_posix() for p in Path('results/E735/v1/'+stage.split('_')[0]).rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E735_key_search.py']
else:raise ValueError(stage)
p=Path('data/metadata/E735_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},before_reference_comparison=stage=='unknown_output'))
if stage=='code':
    safe=['data/processed/E735/search_input.json','src/statistics/unknown_key_junction.py','src/statistics/inverse_word_junction.py','tools/E735_worker_common.py','tools/run_E735_unknown.py']
    p=Path('data/metadata/E735_worker_input_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in safe},no_reference_or_source_sequence_input=True,expected_compiler_transition_sha256=load('results/E734/v1/compiler_receipts.json')[0]['transition_sha256']))
