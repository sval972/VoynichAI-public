from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['src/statistics/end_rewrite_forecast.py','tests/test_end_rewrite_forecast.py','tools/prepare_E725_features.py','tools/run_E725_forecast.py','tools/freeze_E725_stages.py']
elif stage=='output':paths=[p.as_posix() for p in Path('results/E725/v1').rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E725_end_forecast.py']
else:raise ValueError(stage)
dest=Path('data/metadata/E725_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths}))
