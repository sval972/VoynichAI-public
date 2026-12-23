from pathlib import Path
import sys
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
stage=sys.argv[1];verify_bindings(load('data/metadata/E645_preregistration.json')['bindings'])
if stage=='build_method':paths=['tools/build_E645_paper.py','tools/verify_E645_paper.py']
elif stage=='output':
    check_guard('E645_INTERNAL_V012_BUILD');paths=[p.as_posix() for par in ['results/E645/v1','papers/component_cipher_controls/v0.12'] for p in Path(par).rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E645_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),stage=stage,bindings={x:sha(x) for x in paths}))
