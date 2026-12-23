from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E664_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='qualification_code':paths=['src/statistics/forced_dictionary_extension.py','tools/E664_independent_trace.py','tests/test_forced_dictionary_extension.py','tools/run_E664_qualification.py','tools/verify_E664_qualification.py','tools/freeze_E664_stages.py']
elif stage=='qualification_output':
    verify_bindings(load('data/metadata/E664_qualification_code_freeze.json')['bindings']);check_guard('E664_DICTIONARY_EXTENSION_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E664/v1/QUALIFICATION').rglob('*') if p.is_file()]
elif stage=='preparation_code':
    check_guard('E664_INDEPENDENT_EXTENSION_QUALIFICATION_AUDIT');assert load('results/E664/v1/QUALIFICATION/independent_qualification_audit.json')['all_complete']
    paths=['tools/prepare_E664_cases.py','tools/verify_E664_input.py','tools/run_E664_extensions.py','tools/verify_E664_extensions.py','tools/run_E664_predictions.py','tools/verify_and_score_E664_predictions.py','src/statistics/observed_crib_recovery.py','results/E664/v1/QUALIFICATION/independent_qualification_audit.json']
elif stage=='input':
    verify_bindings(load('data/metadata/E664_preparation_code_freeze.json')['bindings']);check_guard('E664_MEDICAL_EXTENSION_CASE_PREPARATION');paths=[p.as_posix() for p in Path('results/E664/v1/INPUT').rglob('*') if p.is_file()]
elif stage=='extension':
    verify_bindings(load('data/metadata/E664_input_freeze.json')['bindings']);check_guard('E664_MEDICAL_FORCED_DICTIONARY_EXTENSION');paths=[p.as_posix() for p in Path('results/E664/v1/EXTENSION').rglob('*') if p.is_file()]
elif stage=='predictions':
    verify_bindings(load('data/metadata/E664_extension_freeze.json')['bindings']);check_guard('E664_AFTER_ADAPTATION_PREDICTIONS');paths=[p.as_posix() for p in Path('results/E664/v1/PREDICTIONS').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E664_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths}))

