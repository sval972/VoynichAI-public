from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['src/statistics/boolean_path_key.py','tests/test_boolean_path_key.py','tools/run_E746_boolean_qualification.py','tools/freeze_E746_stages.py']
elif stage=='output':paths=[p.as_posix() for p in Path('results/E746/v1').rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E746_boolean_qualification.py']
else:raise ValueError(stage)
p=Path('data/metadata/E746_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},source_free_only=True))
