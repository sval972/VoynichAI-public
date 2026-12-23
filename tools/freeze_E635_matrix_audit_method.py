from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
p=Path('data/metadata/E635_matrix_audit_method_freeze.json');assert not p.exists();paths=['tools/verify_E635_fast_matrix.py','tools/freeze_E635_matrix_audit_method.py'];dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_independent_matrix_audit=True,scope='Registered immutable input reuse, actual gateNOTMET result, literal transports/keys, exact-prefix implications and sample-separated members; no native search occurred and no native core needs confirmation',bindings={x:sha(x) for x in paths}))
