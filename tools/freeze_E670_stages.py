from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E670_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':paths=['src/corpus/local_neighborhoods.py','tests/test_local_neighborhoods.py','tools/E670_independent_neighborhoods.py','tools/E670_inputs.py','tools/E670_record_tables.py','tools/run_E670_qualification.py','tools/verify_E670_qualification.py','tools/run_E670_native.py','tools/verify_E670_native.py','tools/freeze_E670_stages.py']
elif stage in ['qualification','native']:
    verify_bindings(load('data/metadata/E670_code_freeze.json')['bindings']);check_guard('E670_NEIGHBORHOOD_QUALIFICATION' if stage=='qualification' else 'E670_NATIVE_NEIGHBORHOODS');paths=[p.as_posix() for p in Path('results/E670/v1/'+stage.upper()).iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E670_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths}))
