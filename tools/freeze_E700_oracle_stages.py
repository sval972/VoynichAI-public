from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E700_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['tools/E700_fraction_grid_oracle.py','tests/test_fraction_grid_oracle.py','tools/run_E700_independent_bound_qualification.py','tools/freeze_E700_oracle_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage=='output':
    verify_bindings(load('data/metadata/E700_oracle_code_freeze.json')['bindings']);check_guard('E700_FRACTION_GRID_ORACLE_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E700/v1/ORACLE_QUALIFICATION').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E700_oracle_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={s:sha(s) for s in paths},before_new_source_preparation=True))
