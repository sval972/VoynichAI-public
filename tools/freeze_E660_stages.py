from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E660_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':paths=['src/statistics/word_power_necessities.py','tools/E660_independent_powers.py','tests/test_word_power_necessities.py','tools/prepare_E660_method_copy.py','logs/E660_method_derivation.json','tools/run_E660_qualification.py','tools/verify_E660_qualification.py','tools/prepare_E660_questions.py','tools/verify_E660_input.py','tools/run_E660_matrix.py','tools/verify_E660_matrix.py','tools/freeze_E660_stages.py']
elif stage=='qualification':
    verify_bindings(load('data/metadata/E660_code_freeze.json')['bindings']);check_guard('E660_WORD_POWER_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E660/v1/QUALIFICATION').rglob('*') if p.is_file()]
elif stage=='input':
    verify_bindings(load('data/metadata/E660_code_freeze.json')['bindings']);check_guard('E660_TRAIN_POWER_QUESTION_PREPARATION');paths=[p.as_posix() for p in Path('results/E660/v1/INPUT').rglob('*') if p.is_file()]
elif stage=='output':
    verify_bindings(load('data/metadata/E660_input_freeze.json')['bindings']);check_guard('E660_TRAIN_WORD_POWER_MATRIX');paths=[p.as_posix() for p in Path('results/E660/v1/ANALYSIS').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E660_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths}))

