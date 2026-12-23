from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E582_preregistration.json')['bindings']);verify_bindings(load('data/metadata/E582_selected_wheel.json')['bindings']);check_guard('E582_LOCAL_PINNED_Z3_PROVENANCE_RECOVERY');target=Path('data/metadata/E582_output_freeze.json');assert not target.exists();paths=[s.as_posix() for s in Path('results/E582/v1').rglob('*') if s.is_file()];dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_wheel_install_audit=True,bindings={s:sha(s) for s in paths},wheel_and_environment_payload_hashes_in_bound_receipts=True))
