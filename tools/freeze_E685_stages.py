from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E685_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['src/statistics/distinct_language_mass.py','tests/test_distinct_language_mass.py','tools/E685_residual_language_oracle.py','tools/run_E685_qualification.py','tools/freeze_E685_stages.py']
    for p in paths:ast.parse(Path(p).read_text(encoding='utf8'))
elif stage=='qualification':
    verify_bindings(load('data/metadata/E685_code_freeze.json')['bindings']);check_guard('E685_DISTINCT_MASS_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E685/v1/QUALIFICATION').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E685_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_actual_mass_computation=True))
