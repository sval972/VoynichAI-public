from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
paths=['tools/extract_E740_static_methods.py','tools/freeze_E740_code.py'];p=Path('data/metadata/E740_code_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={q:sha(q) for q in paths}))
