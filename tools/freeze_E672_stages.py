from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E672_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':paths=['src/corpus/medical_heading_lines.py','tests/test_medical_heading_lines.py','tools/E672_candidates.py','tools/E672_independent_lines.py','tools/run_E672_qualification.py','tools/verify_E672_qualification.py','tools/run_E672_source.py','tools/verify_E672_source.py','tools/freeze_E672_stages.py']
elif stage in ['qualification','source']:
    verify_bindings(load('data/metadata/E672_code_freeze.json')['bindings']);check_guard('E672_HEADING_QUALIFICATION' if stage=='qualification' else 'E672_MEDICAL_HEADING_SOURCE');paths=[p.as_posix() for p in Path('results/E672/v1/'+stage.upper()).iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E672_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths}))
