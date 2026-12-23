from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
stage=sys.argv[1];assert stage in ['code','output'];verify_bindings(load('data/metadata/E637_preregistration.json')['bindings'])
if stage=='code':paths=['src/statistics/sparse_expansion_tables.py','tests/test_sparse_expansion_tables.py','tools/run_E637_sparse_qualification.py','tools/freeze_E637_sparse.py']
else:
    check_guard('E637_SOURCEFREE_SPARSE_QUALIFICATION');verify_bindings(load('data/metadata/E637_code_freeze.json')['bindings']);paths=[p.as_posix() for p in Path('results/E637/v1').rglob('*') if p.is_file()]
p=Path('data/metadata/E637_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},stage=stage,before_independent_audit=True))
