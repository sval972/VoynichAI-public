from pathlib import Path
from datetime import datetime,timezone
import ast,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E710_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    from src.statistics.pinned_boundary_functions import selected_definitions
    records,nodes=selected_definitions('data/raw/external_methods/LR092/files');dest=Path('data/metadata/E710_selected_definitions.json');assert not dest.exists();dump(dest,dict(definitions=records,foreign_definitions_not_yet_executed=True))
    paths=['src/statistics/pinned_boundary_functions.py','tests/test_pinned_boundary_functions.py','tools/E710_independent_oracles.py','tools/run_E710_isolated_controls.py','tools/freeze_E710_stages.py',dest.as_posix()]
elif stage=='output':
    check_guard('E710_ISOLATED_SYNTHETIC_FUNCTIONS');verify_bindings(load('data/metadata/E710_code_freeze.json')['bindings']);paths=[p.as_posix() for p in Path('results/E710/v1').iterdir() if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E710_isolated_controls.py']
else:raise ValueError(stage)
for p in paths:
    if p.endswith('.py'):ast.parse(Path(p).read_text(encoding='utf8'))
p=Path('data/metadata/E710_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={f:sha(f) for f in paths}));print(dict(stage=stage,files=len(paths)))
