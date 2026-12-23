from pathlib import Path
import sys
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
stage=sys.argv[1];verify_bindings(load('data/metadata/E647_preregistration.json')['bindings']);extra={}
if stage=='code':
    paths=['src/statistics/length_profile_scheduler.py','tests/test_length_profile_scheduler.py','tools/run_E647_scheduler_qualification.py','tools/verify_E647_scheduler.py']
    extra=dict(fixtures=47,test_modules=['tests.test_length_profile_scheduler','tests.test_length_cube_refutations','tests.test_finite_support_refutations','tests.test_E640_deep_refutations'])
elif stage=='output':
    verify_bindings(load('data/metadata/E647_code_freeze.json')['bindings']);check_guard('E647_SOURCEFREE_SCHEDULER_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E647/v1').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E647_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),stage=stage,bindings={x:sha(x) for x in paths},**extra))
