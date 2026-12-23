from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E519_preregistration.json');verify_bindings(p['bindings']);verify_bindings(p['runtime_bindings'])
target=Path('data/metadata/E519_output_binding_v1.json');assert not target.exists()
dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={q.as_posix():sha(q) for q in Path('results/E519/v1').iterdir() if q.is_file()},before_independent_audit=True))
