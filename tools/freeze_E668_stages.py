from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E668_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':paths=['src/corpus/ivtff_origin_ledger.py','tests/test_ivtff_origin_ledger.py','tools/E668_candidates.py','tools/E668_independent_origin.py','tools/run_E668_qualification.py','tools/verify_E668_qualification.py','tools/freeze_E668_stages.py']
elif stage=='qualification':
    verify_bindings(load('data/metadata/E668_code_freeze.json')['bindings']);check_guard('E668_ORIGIN_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E668/v1/QUALIFICATION').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E668_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths}))
