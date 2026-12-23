from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
p=Path('data/metadata/E737_audit_code_freeze.json');assert not p.exists();paths=['tools/audit_E737_corridor_archive.py','tools/freeze_E737_audit.py'];dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={q:sha(q) for q in paths}))
