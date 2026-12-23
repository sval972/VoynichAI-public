from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for path in ['data/metadata/E597_preregistration.json','data/metadata/E597_input_freeze.json']:verify_bindings(load(path)['bindings'])
check_guard('E597_CHOSEN_NATIVE_READABILITY');target=Path('data/metadata/E597_output_freeze.json');assert not target.exists();paths=[s.as_posix() for s in Path('results/E597/v1').rglob('*') if s.is_file()];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_product_oracle_and_literal_audit=True,bindings={s:sha(s) for s in paths}))
