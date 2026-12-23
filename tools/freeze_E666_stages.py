from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E666_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':paths=['src/statistics/oracle_lexical_information.py','tests/test_oracle_lexical_information.py','tools/prepare_E666_cases.py','tools/verify_E666_input.py','tools/run_E666_transfer.py','tools/verify_E666_transfer.py','tools/run_E666_predictions.py','tools/verify_and_score_E666_predictions.py','tools/freeze_E666_stages.py']
elif stage=='input':
    verify_bindings(load('data/metadata/E666_code_freeze.json')['bindings']);check_guard('E666_ORACLE_INFORMATION_CASE_PREPARATION');paths=[p.as_posix() for p in Path('results/E666/v1/INPUT').rglob('*') if p.is_file()]
elif stage=='transfer':
    verify_bindings(load('data/metadata/E666_input_freeze.json')['bindings']);check_guard('E666_MISSING_COUNT_VS_MEMBERSHIP_TRANSFER');paths=[p.as_posix() for p in Path('results/E666/v1/TRANSFER').rglob('*') if p.is_file()]
elif stage=='predictions':
    verify_bindings(load('data/metadata/E666_transfer_freeze.json')['bindings']);check_guard('E666_INFORMATION_ARM_FUTURE_PREDICTIONS');paths=[p.as_posix() for p in Path('results/E666/v1/PREDICTIONS').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E666_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths}))

