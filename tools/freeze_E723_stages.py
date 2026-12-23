from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['src/corpus/dcs_junction_pairs.py','tests/test_dcs_junction_pairs.py','tools/run_E723_junction_pairs.py','tools/freeze_E723_stages.py']
elif stage=='output':paths=[p.as_posix() for p in Path('results/E723/v1').rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E723_junction_pairs.py']
else:raise ValueError(stage)
dest=Path('data/metadata/E723_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths}))
