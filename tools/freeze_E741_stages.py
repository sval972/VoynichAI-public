from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['src/corpus/train_graphic_gap_support.py','tests/test_train_graphic_gap_support.py','tools/run_E741_graphic_support.py','tools/freeze_E741_stages.py']
elif stage=='output':paths=[p.as_posix() for p in Path('results/E741/v1').iterdir() if p.is_file()]+['data/metadata/E741_exposure_log.json']
elif stage=='audit_code':paths=['tools/audit_E741_graphic_support.py']
else:raise ValueError(stage)
p=Path('data/metadata/E741_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={q:sha(q) for q in paths}))
