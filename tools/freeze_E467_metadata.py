from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=Path('data/metadata/E467_acquired_source_binding_v1.json');assert not p.exists();verify_bindings(load('data/metadata/E467_preregistration.json')['bindings']);paths=[q.as_posix() for base in ['results/E467/v1','data/raw/E467_reference_metadata'] for q in Path(base).rglob('*') if q.is_file()];dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={q:sha(q) for q in sorted(paths)},before_independent_audit=True))
