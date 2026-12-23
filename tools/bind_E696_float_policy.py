from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E696_preregistration.json')['bindings']);assert not Path('src/statistics/unanchored_literal_search.py').exists();paths=['experiments/E696_FLOAT_POLICY_AMENDMENT.md','tools/bind_E696_float_policy.py'];p=Path('data/metadata/E696_float_policy_binding.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={s:sha(s) for s in paths},before_search_code_and_results=True,zero_tolerance=1e-10,agreement_tolerance=1e-9,acceptance_coin_always_consumed=True))
