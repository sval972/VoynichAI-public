from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E609_preregistration.json')['bindings']);check_guard('E609_SHARED_TRAIN_WORD_CASEPACK');p=Path('data/metadata/E609_output_freeze.json');assert not p.exists();paths=[s.as_posix() for s in Path('results/E609/v1').rglob('*') if s.is_file()]+[s.as_posix() for s in Path('cache/E609_generated').iterdir() if s.is_file()]+['data/metadata/E609_TRAIN_exposure.json'];dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_extended_TRAIN_audit=True,bindings={s:sha(s) for s in paths}))
