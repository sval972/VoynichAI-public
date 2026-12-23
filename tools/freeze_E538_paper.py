from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E538_preregistration.json')['bindings']);check_guard('E538_INTERNAL_PAPER_V010_BUILD');t=Path('data/metadata/E538_build_binding_v1.json');assert not t.exists()
paths=[p for root in ['results/E538/v1','papers/component_cipher_controls/v0.10'] for p in Path(root).rglob('*') if p.is_file()]
dump(t,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,bindings={s.as_posix():sha(s) for s in paths}))
