from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
stage=sys.argv[1];verify_bindings(load('data/metadata/E649_preregistration.json')['bindings'])
if stage=='code':paths=['src/statistics/frozen_length_trace_diagnostic.py','tests/test_frozen_length_trace_diagnostic.py','tools/run_E649_diagnostic.py','tools/verify_E649_diagnostic.py','tools/freeze_E649_stages.py']
elif stage=='output':
    verify_bindings(load('data/metadata/E649_code_freeze.json')['bindings']);check_guard('E649_FROZEN_TRACE_DIAGNOSTIC')
    paths=[p.as_posix() for p in Path('results/E649/v1').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E649_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),stage=stage,bindings={x:sha(x) for x in paths}))
