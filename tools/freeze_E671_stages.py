from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E671_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':paths=['tools/prepare_E671_questions.py','tools/verify_E671_input.py','tools/run_E671_matrix.py','tools/verify_E671_matrix.py','tools/freeze_E671_stages.py']
elif stage in ['input','output']:
    verify_bindings(load('data/metadata/E671_code_freeze.json')['bindings']);check_guard('E671_LOCAL_NECESSITY_INPUT' if stage=='input' else 'E671_LOCAL_STRUCTURAL_MATRIX');paths=[p.as_posix() for p in Path('results/E671/v1/'+('INPUT' if stage=='input' else 'ANALYSIS')).rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E671_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths}))
