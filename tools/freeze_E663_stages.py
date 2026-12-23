from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E663_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':paths=['src/statistics/unit_expansion_crib.py','src/statistics/observed_crib_recovery.py','tests/test_observed_crib_recovery.py','tools/run_E663_qualification.py','tools/verify_E663_qualification.py','tools/prepare_E663_query_pack.py','tools/verify_E663_input.py','tools/run_E663_recoveries.py','tools/verify_E663_recoveries.py','tools/run_E663_probe_predictions.py','tools/verify_and_score_E663_predictions.py','tools/freeze_E663_stages.py']
elif stage=='qualification':
    verify_bindings(load('data/metadata/E663_code_freeze.json')['bindings']);check_guard('E663_OBSERVED_CRIB_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E663/v1/QUALIFICATION').rglob('*') if p.is_file()]
elif stage=='input':
    verify_bindings(load('data/metadata/E663_code_freeze.json')['bindings']);check_guard('E663_FIXED_QUERY_PREPARATION');paths=[p.as_posix() for p in Path('results/E663/v1/INPUT').rglob('*') if p.is_file()]
elif stage=='recovery':
    verify_bindings(load('data/metadata/E663_input_freeze.json')['bindings']);check_guard('E663_FIXED_ORACLE_WORD_RECOVERY');paths=[p.as_posix() for p in Path('results/E663/v1/RECOVERY').rglob('*') if p.is_file()]
elif stage=='predictions':
    verify_bindings(load('data/metadata/E663_recovery_freeze.json')['bindings']);check_guard('E663_MEDICAL_LATER_WORD_PREDICTIONS');paths=[p.as_posix() for p in Path('results/E663/v1/PREDICTIONS').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E663_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths}))

