from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/LR064_preregistration.json')['bindings']);check_guard('LR064_HISTORICAL_VIEWER_MODULE');target=Path('data/metadata/LR064_output_freeze.json');assert not target.exists();paths=[s.as_posix() for d in ['results/LR064/v1','literature/raw/LR064'] for s in Path(d).iterdir() if s.is_file()];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_source_interpretation=True,bindings={s:sha(s) for s in paths}))
