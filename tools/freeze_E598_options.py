from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E598_preregistration.json','data/metadata/E598_input_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E598_SOURCEFREE_OPTION_DECISIONS');target=Path('data/metadata/E598_output_freeze.json');assert not target.exists();paths=[s.as_posix() for s in Path('results/E598/v1').rglob('*') if s.is_file()];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_full_key_option_oracle=True,bindings={s:sha(s) for s in paths}))
