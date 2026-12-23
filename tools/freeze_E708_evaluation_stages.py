from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E708_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':paths=['tools/evaluate_E708_label_transfer.py','tools/freeze_E708_evaluation_stages.py']
elif stage=='audit_code':paths=['tools/audit_E708_source_and_results.py']
elif stage=='output':paths=[p.as_posix() for p in Path('results/E708/v1/EVALUATION').iterdir() if p.is_file()]
else:raise ValueError(stage)
for p in paths:
    if p.endswith('.py'):ast.parse(Path(p).read_text(encoding='utf8'))
dest=Path('data/metadata/E708_evaluation_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={f:sha(f) for f in paths}));print(dict(stage=stage,files=len(paths)))
