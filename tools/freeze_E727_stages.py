from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['src/statistics/lexical_junction.py','tests/test_lexical_junction.py','tools/E727_fixed_systems.py','tools/run_E727_junction.py','tools/freeze_E727_stages.py']
elif stage=='output':paths=[p.as_posix() for p in Path('results/E727/v1').rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E727_junction.py']
else:raise ValueError(stage)
p=Path('data/metadata/E727_'+stage+'_freeze.json');assert not p.exists()
dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths}))
