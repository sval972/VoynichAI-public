from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['src/statistics/junction_local_alignment.py','tests/test_junction_local_alignment.py','tools/run_E724_junction_shape.py','tools/freeze_E724_stages.py']
elif stage=='output':paths=[p.as_posix() for p in Path('results/E724/v1').rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E724_junction_shape.py']
else:raise ValueError(stage)
dest=Path('data/metadata/E724_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths}))
