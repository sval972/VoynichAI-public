from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E654_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='qualification_code':paths=['src/statistics/partial_key_agreement.py','tools/E654_independent_agreement.py','tests/test_partial_key_agreement.py','tools/run_E654_agreement_qualification.py','tools/verify_E654_qualification.py','tools/freeze_E654_stages.py']
elif stage=='qualification_output':
    verify_bindings(load('data/metadata/E654_qualification_code_freeze.json')['bindings']);check_guard('E654_SOURCEFREE_AGREEMENT_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E654/v1/QUALIFICATION').rglob('*') if p.is_file()]
elif stage=='trace_code':
    check_guard('E654_INDEPENDENT_AGREEMENT_QUALIFICATION_AUDIT');assert load('results/E654/v1/QUALIFICATION/independent_qualification_audit.json')['all_complete'];paths=['tools/run_E654_saved_partial_agreement.py','tools/verify_E654_saved_partials.py','results/E654/v1/QUALIFICATION/independent_qualification_audit.json']
elif stage=='trace_output':
    verify_bindings(load('data/metadata/E654_trace_code_freeze.json')['bindings']);check_guard('E654_SAVED_PARTIAL_AGREEMENT');paths=[p.as_posix() for p in Path('results/E654/v1/TRACES').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E654_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),stage=stage,bindings={x:sha(x) for x in paths}))
