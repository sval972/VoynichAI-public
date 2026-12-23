from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
p=Path('data/metadata/E735_selection_code_freeze.json');assert not p.exists();q='tools/select_E735_case.py';dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={q:sha(q)}))
