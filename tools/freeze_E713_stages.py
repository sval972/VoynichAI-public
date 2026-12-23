from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['src/statistics/conditional_boundary_information.py','tests/test_conditional_boundary_information.py','tools/run_E713_fine_information.py','tools/freeze_E713_stages.py']
elif stage=='output':paths=[p.as_posix() for p in Path('results/E713/v1').rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E713_fine_information.py']
else:raise ValueError(stage)
dest=Path('data/metadata/E713_'+stage+'_freeze.json');assert not dest.exists()
dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in sorted(paths)}))
