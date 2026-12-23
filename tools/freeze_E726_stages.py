from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['src/statistics/frozen_forecast_attribution.py','tests/test_frozen_forecast_attribution.py','tools/run_E726_attribution.py','tools/freeze_E726_stages.py']
elif stage=='output':paths=[p.as_posix() for p in Path('results/E726/v1').rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E726_attribution.py']
else:raise ValueError(stage)
dest=Path('data/metadata/E726_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths}))
