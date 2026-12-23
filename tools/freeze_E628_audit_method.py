from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
p=Path('data/metadata/E628_audit_method_freeze.json');assert not p.exists();paths=['tools/verify_E628_control_replay.py','tools/freeze_E628_audit_method.py'];dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,scope='Implementation of registered literal/row/deterministic-witness/delayed-baseline audit; no search changes',bindings={x:sha(x) for x in paths}))
