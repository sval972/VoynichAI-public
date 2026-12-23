from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E667_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':paths=['tools/prepare_E667_points.py','tools/verify_E667_input.py','tools/run_E667_sensitivity.py','tools/verify_E667_sensitivity.py','tools/run_E667_predictions.py','tools/verify_and_score_E667_predictions.py','tools/freeze_E667_stages.py']
elif stage=='input':
    verify_bindings(load('data/metadata/E667_code_freeze.json')['bindings']);check_guard('E667_BUDGET_POINT_PREPARATION');paths=[p.as_posix() for p in Path('results/E667/v1/INPUT').rglob('*') if p.is_file()]
elif stage=='transfer':
    verify_bindings(load('data/metadata/E667_input_freeze.json')['bindings']);check_guard('E667_FIXED_BUDGET_SENSITIVITY');paths=[p.as_posix() for p in Path('results/E667/v1/TRANSFER').rglob('*') if p.is_file()]
elif stage=='predictions':
    verify_bindings(load('data/metadata/E667_transfer_freeze.json')['bindings']);check_guard('E667_SENSITIVITY_FUTURE_PREDICTIONS');paths=[p.as_posix() for p in Path('results/E667/v1/PREDICTIONS').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E667_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths}))

