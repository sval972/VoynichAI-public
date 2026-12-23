from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['src/statistics/grammar_relabeling.py','tests/test_grammar_relabeling.py','tools/run_E743_grammar_symmetry.py','tools/freeze_E743_stages.py']
elif stage=='output':paths=[p.as_posix() for p in Path('results/E743/v1').iterdir() if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E743_grammar_symmetry.py']
else:raise ValueError(stage)
p=Path('data/metadata/E743_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={q:sha(q) for q in paths}))
