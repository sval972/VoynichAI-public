from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E657_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':paths=['src/statistics/partial_map_prediction.py','tests/test_partial_map_prediction.py','tools/run_E657_qualification.py','tools/verify_E657_qualification.py','tools/run_E657_word_predictions.py','tools/verify_E657_predictions.py','tools/freeze_E657_stages.py']
elif stage=='qualification':
    verify_bindings(load('data/metadata/E657_code_freeze.json')['bindings']);check_guard('E657_SOURCEFREE_PREDICTION_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E657/v1/QUALIFICATION').rglob('*') if p.is_file()]
elif stage=='output':
    verify_bindings(load('data/metadata/E657_code_freeze.json')['bindings']);check_guard('E657_SAVED_MAP_NEW_WORD_PREDICTIONS');paths=[p.as_posix() for p in Path('results/E657/v1/PREDICTIONS').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E657_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths}))

