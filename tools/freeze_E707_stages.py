from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E707_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':paths=['src/statistics/unlocalized_cribs.py','tests/test_unlocalized_cribs.py','tools/E707_full_key_oracle.py','tools/run_E707_finite_controls.py','tools/freeze_E707_stages.py']
elif stage=='output':
    verify_bindings(load('data/metadata/E707_code_freeze.json')['bindings']);check_guard('E707_UNKNOWN_ASSOCIATION_FINITE_CONTROLS');paths=[p.as_posix() for p in Path('results/E707/v1').iterdir() if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E707_finite_controls.py']
else:raise ValueError(stage)
for p in paths:
    if p.endswith('.py'):ast.parse(Path(p).read_text(encoding='utf8'))
dest=Path('data/metadata/E707_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={f:sha(f) for f in paths},no_actual_source_or_native_use=True));print(dict(stage=stage,files=len(paths)))
