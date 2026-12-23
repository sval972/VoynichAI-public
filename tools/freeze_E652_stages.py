from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E652_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='qualification_code':paths=['src/statistics/fixed_key_word_readings.py','tests/test_fixed_key_word_readings.py','tools/E652_independent_readings.py','tools/run_E652_reader_qualification.py','tools/verify_E652_qualification.py','tools/freeze_E652_stages.py']
elif stage=='qualification_output':
    verify_bindings(load('data/metadata/E652_qualification_code_freeze.json')['bindings']);check_guard('E652_FIXED_READER_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E652/v1/QUALIFICATION').rglob('*') if p.is_file()]
elif stage=='trace_code':
    check_guard('E652_INDEPENDENT_READER_QUALIFICATION_AUDIT');assert load('results/E652/v1/QUALIFICATION/independent_qualification_audit.json')['all_complete'];paths=['tools/run_E652_saved_key_information.py','tools/verify_E652_saved_keys.py','results/E652/v1/QUALIFICATION/independent_qualification_audit.json']
elif stage=='trace_output':
    verify_bindings(load('data/metadata/E652_trace_code_freeze.json')['bindings']);check_guard('E652_SAVED_KEY_INFORMATION_DIAGNOSIS');paths=[p.as_posix() for p in Path('results/E652/v1/TRACES').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E652_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),stage=stage,bindings={x:sha(x) for x in paths}))
