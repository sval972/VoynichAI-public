from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E659_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':paths=['src/statistics/directional_length_necessities.py','tools/E659_independent_lengths.py','tests/test_directional_length_necessities.py','tools/prepare_E659_method_copy.py','logs/E659_method_derivation.json','tools/run_E659_qualification.py','tools/verify_E659_qualification.py','tools/prepare_E659_questions.py','tools/verify_E659_input.py','tools/run_E659_matrix.py','tools/verify_E659_matrix.py','tools/freeze_E659_stages.py']
elif stage=='qualification':
    verify_bindings(load('data/metadata/E659_code_freeze.json')['bindings']);check_guard('E659_DIRECTION_LENGTH_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E659/v1/QUALIFICATION').rglob('*') if p.is_file()]
elif stage=='input':
    verify_bindings(load('data/metadata/E659_code_freeze.json')['bindings']);check_guard('E659_TRAIN_DIRECTION_QUESTION_PREPARATION');paths=[p.as_posix() for p in Path('results/E659/v1/INPUT').rglob('*') if p.is_file()]
elif stage=='output':
    verify_bindings(load('data/metadata/E659_input_freeze.json')['bindings']);check_guard('E659_TRAIN_DIRECTION_LENGTH_MATRIX');paths=[p.as_posix() for p in Path('results/E659/v1/ANALYSIS').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E659_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths}))

