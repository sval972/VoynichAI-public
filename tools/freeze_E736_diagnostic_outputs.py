from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
p=Path('data/metadata/E736_output_freeze.json');assert not p.exists();paths=[p.as_posix() for version in ['v1','v2'] for p in (Path('results/E736')/version).iterdir() if p.is_file()]
dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={q:sha(q) for q in paths}))
