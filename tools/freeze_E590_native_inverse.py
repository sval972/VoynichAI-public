from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E590_preregistration.json','data/metadata/E590_input_freeze.json']:verify_bindings(load(p)['bindings'])
verify_bindings(load('data/metadata/E590_input_freeze.json')['audit_only_bindings']);check_guard('E590_NATIVE_INVERSE_FEASIBILITY');target=Path('data/metadata/E590_output_freeze.json');assert not target.exists();paths=[p.as_posix() for p in Path('results/E590/v1').rglob('*') if p.is_file()];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_literal_source_audit=True,bindings={s:sha(s) for s in paths}))
