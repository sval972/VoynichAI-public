from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E662_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':paths=['src/statistics/composite_sign_controls.py','tests/test_composite_sign_controls.py','tools/run_E662_qualification.py','tools/verify_E662_qualification.py','tools/prepare_E662_medical_controls.py','tools/verify_E662_medical_controls.py','tools/freeze_E662_stages.py']
elif stage=='qualification':
    verify_bindings(load('data/metadata/E662_code_freeze.json')['bindings']);check_guard('E662_COMPOSITE_SIGN_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E662/v1/QUALIFICATION').rglob('*') if p.is_file()]
elif stage=='output':
    verify_bindings(load('data/metadata/E662_code_freeze.json')['bindings']);check_guard('E662_FRESH_MEDICAL_CONTROL_CONSTRUCTION');paths=[p.as_posix() for p in Path('results/E662/v1/CONTROLS').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E662_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths}))

