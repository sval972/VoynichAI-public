from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E678_'+n+'.json')['bindings'])
stage=sys.argv[1]
if stage=='source_code':
    paths=['tools/build_E678_source_lattices.py','tools/evaluate_E678_frozen_lattices.py','tools/freeze_E678_source_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage=='source_output':
    verify_bindings(load('data/metadata/E678_source_code_freeze.json')['bindings']);check_guard('E678_SOURCE_ONLY_LATTICES');paths=[p.as_posix() for p in Path('results/E678/v1/SOURCE').iterdir() if p.is_file()];assert load('results/E678/v1/SOURCE/summary.json')['status']=='COMPLETE'
elif stage=='evaluation_output':
    verify_bindings(load('data/metadata/E678_source_output_freeze.json')['bindings']);check_guard('E678_FROZEN_LITERAL_ANSWER_COMPARISON');paths=[p.as_posix() for p in Path('results/E678/v1/EVALUATION').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E678_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},source_output_precedes_target_evaluation=True,no_rule_or_unknown_repair=True))
