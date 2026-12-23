from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha,load
paths=['experiments/E167_design_brief.md','experiments/E167_mask_support_protocol_v1.md','src/imaging/mask_support.py','tests/test_mask_support.py','experiments/FRONTEND_INFORMATION_BRANCH_v1.md'];p=Path('data/metadata/FIT_design_context_at_E166_execution_v1.json');assert not p.exists();dump(p,dict(recorded_utc=datetime.now(timezone.utc).isoformat(),E166_acquisition_started_utc=load('data/metadata/E166_exposure.json')['started_utc'],scope='FIT-only proposed mask-support and finer-vertical information designs',hashes={q:sha(q) for q in paths},CAL_text_pixels_used_for_these_designs=False,source_features_computed_for_proposals=False,proposals_are_not_registered_fitting_experiments=True,chronology_note='Proposals and source-free mask fixtures were drafted before E166 acquisition in this session. This hash ledger is recorded after acquisition began; filesystem timing is not independent proof of an earlier freeze.',FINAL_unselected_author_test_native_exposed=False))
