from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','qualification_code_freeze','preparation_code_freeze']:verify_bindings(load('data/metadata/E664_'+n+'.json')['bindings'])
stage=sys.argv[1]
if stage=='code':paths=['experiments/E664_LENGTH_BRANCH_QUALIFICATION_ADDENDUM.md','tools/run_E664_length_branch_qualification.py','tools/verify_E664_length_branches.py','tools/run_E664_extensions_branch_qualified.py','tools/freeze_E664_length_branches.py']
elif stage=='output':
    check_guard('E664_LENGTH_BRANCH_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E664/v1/LENGTH_BRANCH_QUALIFICATION').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E664_length_branch_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),before_medical_extension_outcomes=True,bindings={x:sha(x) for x in paths}))

