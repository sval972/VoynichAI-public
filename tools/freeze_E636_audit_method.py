from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
p=Path('data/metadata/E636_audit_method_freeze.json');assert not p.exists();paths=['tools/verify_E636_no_core_proposals.py','tools/freeze_E636_audit_method.py'];dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_independent_verification=True,scope='Actual zero-core outcome: primaryFAIL,matched controlsNA,secondary literal positives and inherited/sample-prefix/member evidence; no nonexistent negative certified',bindings={x:sha(x) for x in paths}))
