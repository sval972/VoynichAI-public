from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E591_preregistration.json')['bindings']);check_guard('E591_FIXED_HISTORICAL_IMAGE_ACQUISITION');paths=[s.as_posix() for d in ['results/E591/v1','data/images/E591'] for s in Path(d).rglob('*') if s.is_file()];target=Path('data/metadata/E591_output_freeze.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_preview_audit_and_manual_views=True,bindings={s:sha(s) for s in paths}))
