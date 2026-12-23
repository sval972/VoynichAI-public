from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['src/statistics/label_recurrence.py','tests/test_label_recurrence.py','tools/run_E720_label_recurrence.py','tools/freeze_E720_stages.py']
elif stage=='output':paths=[p.as_posix() for p in Path('results/E720/v1').rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E720_label_recurrence.py']
else:raise ValueError(stage)
dest=Path('data/metadata/E720_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths}))
