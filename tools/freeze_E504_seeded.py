from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E504_preregistration.json')['bindings']);p=Path('data/metadata/E504_output_binding_v1.json');assert not p.exists()
dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={q.as_posix():sha(q) for q in Path('results/E504/v1').iterdir() if q.is_file()},additional_reused_regression_bounds={'data/metadata/E497_preregistration.json':sha('data/metadata/E497_preregistration.json')},before_independent_audit=True))
