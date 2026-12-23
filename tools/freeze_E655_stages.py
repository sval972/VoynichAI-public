from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E655_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='qualification_code':paths=['src/statistics/length_capacity_matching.py','tools/E655_independent_capacity.py','tests/test_length_capacity_matching.py','tools/run_E655_length_qualification.py','tools/verify_E655_qualification.py','tools/freeze_E655_stages.py']
elif stage=='qualification_output':
    verify_bindings(load('data/metadata/E655_qualification_code_freeze.json')['bindings']);check_guard('E655_SOURCEFREE_LENGTH_CAPACITY_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E655/v1/QUALIFICATION').rglob('*') if p.is_file()]
elif stage=='preparation_code':
    check_guard('E655_INDEPENDENT_LENGTH_QUALIFICATION_AUDIT');assert load('results/E655/v1/QUALIFICATION/independent_qualification_audit.json')['all_complete'];paths=['tools/prepare_E655_length_questions.py','tools/verify_E655_input.py','tools/run_E655_length_matrix.py','tools/verify_E655_length_matrix.py','results/E655/v1/QUALIFICATION/independent_qualification_audit.json']
elif stage=='input':
    verify_bindings(load('data/metadata/E655_preparation_code_freeze.json')['bindings']);check_guard('E655_TRAIN_LENGTH_QUESTION_PREPARATION');paths=[p.as_posix() for p in Path('results/E655/v1/INPUT').rglob('*') if p.is_file()]
elif stage=='input_audit':
    check_guard('E655_INDEPENDENT_LENGTH_INPUT_AUDIT');assert load('results/E655/v1/INPUT/independent_input_audit.json')['all_complete'];paths=['results/E655/v1/INPUT/independent_input_audit.json']
elif stage=='output':
    verify_bindings(load('data/metadata/E655_input_audit_freeze.json')['bindings']);check_guard('E655_TRAIN_LENGTH_CAPACITY_MATRIX');paths=[p.as_posix() for p in Path('results/E655/v1/ANALYSIS').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E655_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),stage=stage,bindings={x:sha(x) for x in paths}))
