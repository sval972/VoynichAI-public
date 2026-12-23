from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E573_preregistration.json')['bindings']);check_guard('E573_FINITE_CYLINDER_UNION_CONTROLS');target=Path('data/metadata/E573_output_freeze.json');assert not target.exists();paths=[p.as_posix() for p in Path('results/E573/v1').rglob('*') if p.is_file()];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_literal_membership_audit=True,bindings={s:sha(s) for s in paths}))
