from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E653_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='qualification_code':paths=['src/corpus/source_view_projection.py','tools/E653_independent_projection.py','tests/test_source_view_projection.py','tools/run_E653_projection_qualification.py','tools/verify_E653_projection_qualification.py','tools/freeze_E653_stages.py']
elif stage=='qualification_output':
    verify_bindings(load('data/metadata/E653_qualification_code_freeze.json')['bindings']);check_guard('E653_SOURCEFREE_VIEW_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E653/v1/QUALIFICATION').rglob('*') if p.is_file()]
elif stage=='source_code':
    check_guard('E653_INDEPENDENT_VIEW_QUALIFICATION_AUDIT');assert load('results/E653/v1/QUALIFICATION/independent_qualification_audit.json')['all_complete'];paths=['tools/run_E653_medical_projection.py','tools/verify_E653_medical_projection.py','results/E653/v1/QUALIFICATION/independent_qualification_audit.json']
elif stage=='source_output':
    verify_bindings(load('data/metadata/E653_source_code_freeze.json')['bindings']);check_guard('E653_EXTERNAL_MEDICAL_VIEW_PROJECTION');paths=[p.as_posix() for p in Path('results/E653/v1/SOURCE').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E653_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),stage=stage,bindings={x:sha(x) for x in paths}))
