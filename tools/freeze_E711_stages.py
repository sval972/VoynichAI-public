from pathlib import Path
from datetime import datetime,timezone
import ast,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E711_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':paths=['src/statistics/word_inventory_null.py','tools/E711_ordered_event_oracle.py','tests/test_word_inventory_null.py','tools/run_E711_exact_null_controls.py','tools/freeze_E711_stages.py']
elif stage=='output':
    check_guard('E711_EXACT_WORD_PERMUTATION_CONTROLS');verify_bindings(load('data/metadata/E711_code_freeze.json')['bindings']);paths=[p.as_posix() for p in Path('results/E711/v1').iterdir() if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E711_exact_null_controls.py']
else:raise ValueError(stage)
for p in paths:
    if p.endswith('.py'):ast.parse(Path(p).read_text(encoding='utf8'))
p=Path('data/metadata/E711_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={f:sha(f) for f in paths}));print(dict(stage=stage,files=len(paths)))
