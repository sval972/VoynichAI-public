from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
stage=sys.argv[1]
if stage=='code':
    paths=['src/statistics/unknown_key_junction.py','src/statistics/inverse_word_junction.py','src/statistics/relaxed_key_domains.py','src/statistics/pruned_key_junction.py','tools/E745_worker_common.py','tools/run_E745_known.py','tools/run_E745_pruning.py','tools/run_E745_base.py','tools/run_E745_filtered.py','tools/freeze_E745_stages.py','tools/gate_E745_phases.py']
elif stage in ('known_output','pruning_output','unknown_output'):
    arms={'known_output':['known'],'pruning_output':['pruning'],'unknown_output':['base','filtered']}[stage]
    paths=[p.as_posix() for arm in arms for p in Path('results/E745/v1',arm).rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E745_fresh_control.py']
else:raise ValueError(stage)
p=Path('data/metadata/E745_'+stage+'_freeze.json');assert not p.exists() and paths
dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},before_reference_comparison=stage in ('pruning_output','unknown_output')))
if stage=='code':
    safe=['data/processed/E745/search_input.json']+[p for p in paths if p!='tools/run_E745_known.py' and p!='tools/gate_E745_phases.py' and p!='tools/freeze_E745_stages.py']
    dump(Path('data/metadata/E745_worker_input_freeze.json'),dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in safe},no_reference_or_provider_input=True,expected_compiler_transition_sha256='e4af825d7e82dffb4ffdb13d831b507a9cd67d725a1f173501f137834e12ba84'))
