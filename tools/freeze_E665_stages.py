from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E665_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':paths=['src/statistics/bounded_lexical_omissions.py','tools/E665_independent_omission_trace.py','tests/test_bounded_lexical_omissions.py','tools/run_E665_qualification.py','tools/verify_E665_qualification.py','tools/freeze_E665_stages.py']
elif stage=='output':
    verify_bindings(load('data/metadata/E665_code_freeze.json')['bindings']);check_guard('E665_BOUNDED_OMISSION_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E665/v1/QUALIFICATION').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E665_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths}))

