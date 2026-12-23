from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E525_preregistration.json');verify_bindings(p['bindings']);verify_bindings(p['runtime_bindings']);check_guard('E525_FROZEN_VAL_ACQUISITION');target=Path('data/metadata/E525_source_binding_v1.json');assert not target.exists();paths=[s for root in ['results/E525/v1','data/raw/E525_DCS_VAL_chapters'] for s in Path(root).rglob('*') if s.is_file()]
dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_VAL_text_evaluation=True,bindings={s.as_posix():sha(s) for s in paths}))
