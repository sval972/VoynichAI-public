from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/LR063_preregistration.json')['bindings']);check_guard('LR063_HISTORICAL_MANIFEST_READINESS');target=Path('data/metadata/LR063_output_freeze.json');assert not target.exists();paths=[s.as_posix() for folder in ['results/LR063/v1','literature/raw/LR063'] for s in Path(folder).rglob('*') if s.is_file()];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_route_audit=True,bindings={s:sha(s) for s in paths}))
