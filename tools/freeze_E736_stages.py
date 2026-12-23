from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['src/statistics/root_branching_diagnostic.py','src/statistics/inverse_word_junction.py','tests/test_root_branching_diagnostic.py','tools/run_E736_root_diagnostic.py','tools/freeze_E736_stages.py']
elif stage=='output':paths=[p.as_posix() for p in Path('results/E736/v1').iterdir() if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E736_root_diagnostic.py']
else:raise ValueError(stage)
p=Path('data/metadata/E736_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={q:sha(q) for q in paths}))
