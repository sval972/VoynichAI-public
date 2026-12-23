from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['src/imaging/fixed_quadrants.py','tests/test_fixed_quadrants.py','tools/run_E714_first_leaf.py','tools/freeze_E714_stages.py']
elif stage=='images':paths=[p.as_posix() for root in ['data/raw/external_images/E714','results/E714/v1'] for p in Path(root).rglob('*') if p.is_file()]
elif stage=='observations':paths=[p.as_posix() for p in Path('results/E714/v1/visual_observations').rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E714_first_leaf.py']
else:raise ValueError(stage)
dest=Path('data/metadata/E714_'+stage+'_freeze.json');assert not dest.exists()
dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in sorted(paths)}))
