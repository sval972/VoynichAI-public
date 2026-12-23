from pathlib import Path
import sys
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
stage=sys.argv[1];verify_bindings(load('data/metadata/E648_preregistration.json')['bindings']);extra={}
if stage=='code':
    paths=['src/statistics/proof_guided_length_search.py','tests/test_proof_guided_length_search.py','tests/test_E648_ledger.py','tools/E648_independent_ledger.py','tools/run_E648_loop_qualification.py','tools/verify_E648_loop_qualification.py'];extra=dict(fixtures=59,test_modules=['tests.test_proof_guided_length_search','tests.test_E648_ledger','tests.test_length_profile_scheduler','tests.test_length_cube_refutations','tests.test_finite_support_refutations','tests.test_E640_deep_refutations'])
elif stage=='qualification_output':
    verify_bindings(load('data/metadata/E648_code_freeze.json')['bindings']);check_guard('E648_LOOP_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E648/v1/QUALIFICATION').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E648_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),stage=stage,bindings={x:sha(x) for x in paths},**extra))
