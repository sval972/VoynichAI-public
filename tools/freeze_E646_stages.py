from pathlib import Path
import sys
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
stage=sys.argv[1];verify_bindings(load('data/metadata/E646_preregistration.json')['bindings']);extra={}
if stage=='code':
    paths=['src/statistics/fixed_length_refutation_support.py','src/statistics/length_cube_refutation.py','src/statistics/length_cube_refutation_verifier.py','tests/test_length_cube_refutations.py','tools/run_E646_length_cube_qualification.py','tools/verify_E646_length_cubes.py','data/metadata/E646_profile_trace_derivation.json']
    extra=dict(fixtures=45,test_modules=['tests.test_length_cube_refutations','tests.test_fixed_length_support','tests.test_finite_support_refutations','tests.test_E640_deep_refutations'])
elif stage=='output':
    verify_bindings(load('data/metadata/E646_code_freeze.json')['bindings']);check_guard('E646_LENGTH_CUBE_QUALIFICATION');paths=[f.as_posix() for f in Path('results/E646/v1').rglob('*') if f.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E646_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),stage=stage,bindings={x:sha(x) for x in paths},**extra))
