from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['src/statistics/frozen_key_pair.py','tests/test_frozen_key_pair.py','tools/run_E751_pair.py','tools/freeze_E751_stages.py']
elif stage=='output':paths=[p.as_posix() for p in Path('results/E751/v1').rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E751_pair.py']
else:raise ValueError(stage)
p=Path('data/metadata/E751_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths}))
