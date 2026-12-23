from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E486_preregistration.json')['bindings']);p=Path('data/metadata/E486_output_binding_v1.json');assert not p.exists()
paths=[q.as_posix() for root in ['results/E486/v1','data/raw/E486_Indic_derivatives'] for q in Path(root).rglob('*') if q.is_file()]
dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={s:sha(s) for s in paths},before_independent_audit=True))
