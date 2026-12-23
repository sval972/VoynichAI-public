from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['src/corpus/train_label_prose.py','tests/test_train_label_prose.py','tools/run_E719_label_prose.py','tools/freeze_E719_stages.py']
elif stage=='output':paths=[p.as_posix() for p in Path('results/E719/v1').rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E719_label_prose.py']
else:raise ValueError(stage)
dest=Path('data/metadata/E719_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths}))
