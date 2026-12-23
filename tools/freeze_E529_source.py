from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E529_preregistration.json');verify_bindings(p['bindings']);check_guard('E529_PINNED_COORDINATE_SOURCE');target=Path('data/metadata/E529_output_binding_v1.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,bindings={s.as_posix():sha(s) for root in ['results/E529/v1','data/raw/E529_Archetype_source'] for s in Path(root).rglob('*') if s.is_file()}))
