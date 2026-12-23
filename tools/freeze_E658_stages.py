from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E658_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':paths=['src/statistics/fixed_partial_word_reading.py','tools/E658_independent_word_reading.py','tests/test_fixed_partial_word_reading.py','tools/run_E658_qualification.py','tools/verify_E658_qualification.py','tools/run_E658_inverse_predictions.py','tools/verify_E658_inverse_predictions.py','tools/freeze_E658_stages.py']
elif stage=='qualification':
    verify_bindings(load('data/metadata/E658_code_freeze.json')['bindings']);check_guard('E658_SOURCEFREE_INVERSE_READING_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E658/v1/QUALIFICATION').rglob('*') if p.is_file()]
elif stage=='output':
    verify_bindings(load('data/metadata/E658_code_freeze.json')['bindings']);check_guard('E658_SAVED_PARTIAL_INVERSE_PREDICTIONS');paths=[p.as_posix() for p in Path('results/E658/v1/READINGS').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E658_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths}))

