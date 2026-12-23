from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
p=Path('data/metadata/E728_audit_code_freeze.json');assert not p.exists();q='tools/audit_E728_sources.py'
dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={q:sha(q)}))
