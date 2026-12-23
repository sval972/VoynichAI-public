from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
p=Path('data/metadata/E634_audit_method_freeze.json');assert not p.exists();paths=['tools/verify_E634_boolean_matrix.py','tools/freeze_E634_audit_method.py'];dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,scope='Registered input/class/transport/literal/baseline audit of actual gateNOTMET outcome; no native search or feature changes',bindings={x:sha(x) for x in paths}))
