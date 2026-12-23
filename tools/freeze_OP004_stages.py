from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['src/corpus/retained_transfer.py','tests/test_retained_transfer.py','tools/run_OP004_partial_retention.py','tools/freeze_OP004_stages.py']
elif stage=='output':paths=[p.as_posix() for p in Path('results/OP004/v1').rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_OP004_partial_retention.py']
else:raise ValueError(stage)
dest=Path('data/metadata/OP004_'+stage+'_freeze.json');assert not dest.exists()
dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in sorted(paths)}))
