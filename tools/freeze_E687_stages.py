from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E687_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['src/statistics/reset_copy_reader.py','tests/test_reset_copy_reader.py','tools/E687_independent_copy.py','tools/run_E687_exhaustive_copy_controls.py','tools/freeze_E687_stages.py']
    for p in paths:ast.parse(Path(p).read_text(encoding='utf8'))
elif stage=='qualification':
    verify_bindings(load('data/metadata/E687_code_freeze.json')['bindings']);check_guard('E687_EXHAUSTIVE_RESET_COPY_CONTROLS');paths=[p.as_posix() for p in Path('results/E687/v1/QUALIFICATION').iterdir() if p.is_file()]
else:raise ValueError(stage)
dest=Path('data/metadata/E687_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},before_native_initial_inventory=True))
