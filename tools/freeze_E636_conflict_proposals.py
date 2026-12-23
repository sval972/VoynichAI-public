from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E636_preregistration.json')['bindings']);check_guard('E636_NATIVE_CONFLICT_PROPOSALS');assert load('results/E636/v1/PROPOSALS/summary.json')['status'] in ['COMPLETE_PROPOSAL_PHASE','TIME_OR_STOP_CENSORED'];p=Path('data/metadata/E636_proposal_output_freeze.json');assert not p.exists();paths=[x.as_posix() for x in Path('results/E636/v1/PROPOSALS').rglob('*') if x.is_file()];dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_independent_verification_prior_keys_and_matched_teachers=True,bindings={x:sha(x) for x in paths}))
