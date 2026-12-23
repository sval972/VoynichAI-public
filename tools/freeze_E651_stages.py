from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E651_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='qualification_code':paths=['src/corpus/lossless_external_index.py','src/corpus/external_index_summary.py','tools/E651_independent_index.py','tests/test_lossless_external_index.py','tools/run_E651_index_qualification.py','tools/verify_E651_qualification.py','tools/freeze_E651_stages.py']
elif stage=='qualification_output':
    verify_bindings(load('data/metadata/E651_qualification_code_freeze.json')['bindings']);check_guard('E651_SOURCEFREE_INDEX_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E651/v1/QUALIFICATION').rglob('*') if p.is_file()]
elif stage=='source_code':
    check_guard('E651_INDEPENDENT_INDEX_QUALIFICATION_AUDIT');assert load('results/E651/v1/QUALIFICATION/independent_qualification_audit.json')['all_complete']
    paths=['tools/run_E651_medical_source_index.py','tools/verify_E651_medical_index.py','results/E651/v1/QUALIFICATION/independent_qualification_audit.json']
elif stage=='source_output':
    verify_bindings(load('data/metadata/E651_source_code_freeze.json')['bindings']);check_guard('E651_EXTERNAL_MEDICAL_DEVELOPMENT_INDEX');paths=[p.as_posix() for p in Path('results/E651/v1/SOURCE').rglob('*') if p.is_file()]+['data/metadata/E651_source_index_exposure.json']
else:raise ValueError(stage)
p=Path('data/metadata/E651_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),stage=stage,bindings={x:sha(x) for x in paths}))
