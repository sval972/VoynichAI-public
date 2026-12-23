from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E505_preregistration.json')['bindings']);assert load('results/E505/v1/summary.json')['status']=='COMPLETE_EXECUTION';p=Path('data/metadata/E505_output_binding_v1.json');assert not p.exists()
dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={q.as_posix():sha(q) for q in Path('results/E505/v1').iterdir() if q.is_file()},before_independent_audit=True))
