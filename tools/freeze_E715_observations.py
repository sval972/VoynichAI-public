from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
paths=['results/E715/v1/view_receipt.json','results/E715/v1/visual_observations.json','tools/freeze_E715_observations.py']
dest=Path('data/metadata/E715_observations_freeze.json');assert not dest.exists()
dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},
    before_external_caption_or_name_query=True,one_view_closed=True))
