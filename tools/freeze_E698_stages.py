from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E698_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['src/statistics/soft_boundary_prior.py','tests/test_soft_boundary_prior.py','tools/E698_exhaustive_boundary_oracle.py','tools/run_E698_boundary_qualification.py','tools/freeze_E698_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage=='output':
    verify_bindings(load('data/metadata/E698_code_freeze.json')['bindings']);check_guard('E698_SOURCEFREE_SOFT_BOUNDARY_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E698/v1/QUALIFICATION').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E698_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={s:sha(s) for s in paths},sourcefree_only=True))
