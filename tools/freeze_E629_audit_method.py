from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
p=Path('data/metadata/E629_audit_method_freeze.json');assert not p.exists();paths=['tools/verify_E629_native_replay.py','tools/freeze_E629_audit_method.py'];dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,scope='Registered literal/projection/delayed-prior audit; unpaired negatives retained as unknown',bindings={x:sha(x) for x in paths}))
