from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
paths=['results/E716/v2/view_receipt.json','results/E716/v2/visual_observations.json','tools/freeze_E716_v2_observations.py']
dest=Path('data/metadata/E716_v2_observations_freeze.json');assert not dest.exists()
dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},
    before_further_documentary_lookup=True,one_view_scope_closed=True,declared_name_supplied=True))
