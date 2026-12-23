from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['tools/run_LR095_exact_asset.py','tools/freeze_LR095_stages.py']
elif stage=='output':paths=[p.as_posix() for root in ['data/raw/external_images/LR095','results/LR095/v1'] for p in Path(root).rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_LR095_exact_asset.py']
else:raise ValueError(stage)
dest=Path('data/metadata/LR095_'+stage+'_freeze.json');assert not dest.exists()
dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in sorted(paths)}))
