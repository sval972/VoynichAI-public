from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E709_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':paths=['src/statistics/boundary_information.py','tests/test_boundary_information.py','tools/E709_entropy_oracle.py','tools/run_E709_information_controls.py','tools/freeze_E709_stages.py']
elif stage=='output':
    check_guard('E709_SOURCEFREE_INFORMATION_AND_PERMUTATIONS');verify_bindings(load('data/metadata/E709_code_freeze.json')['bindings']);paths=[p.as_posix() for p in Path('results/E709/v1').iterdir() if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E709_information_controls.py']
else:raise ValueError(stage)
for p in paths:
    if p.endswith('.py'):ast.parse(Path(p).read_text(encoding='utf8'))
dest=Path('data/metadata/E709_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths}));print(dict(stage=stage,files=len(paths)))
