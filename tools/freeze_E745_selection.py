from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
paths=['tools/select_E745_fresh_control.py','tools/freeze_E745_selection.py','src/corpus/fresh_known_key_control.py','tests/test_fresh_known_key_control.py'];p=Path('data/metadata/E745_selection_code_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={q:sha(q) for q in paths}))
