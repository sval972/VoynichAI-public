from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['tools/run_E716_documented_caption.py','tools/freeze_E716_stages.py']
elif stage=='image':paths=[p.as_posix() for root in ['data/raw/external_images/E716','results/E716/v1'] for p in Path(root).rglob('*') if p.is_file()]
elif stage=='observations':paths=['results/E716/v1/view_receipt.json','results/E716/v1/visual_observations.json']
else:raise ValueError(stage)
dest=Path('data/metadata/E716_'+stage+'_freeze.json');assert not dest.exists()
dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in sorted(paths)}))
