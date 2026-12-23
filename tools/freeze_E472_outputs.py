from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=Path('data/metadata/E472_completed_outputs_binding_v1.json');assert not p.exists()
verify_bindings(load('data/metadata/E472_preregistration.json')['bindings'])
paths=sorted(v.as_posix() for v in Path('results/E472/v1').rglob('*') if v.is_file())
dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={v:sha(v) for v in paths},
            before_independent_audit=True))
