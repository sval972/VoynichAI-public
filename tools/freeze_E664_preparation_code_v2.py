from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','qualification_code_freeze','qualification_output_freeze']:verify_bindings(load('data/metadata/E664_'+n+'.json')['bindings'])
check_guard('E664_INDEPENDENT_EXTENSION_QUALIFICATION_AUDIT');assert load('results/E664/v1/QUALIFICATION/independent_qualification_audit.json')['all_complete']
receipt=Path('logs/E664_freezer_dependency_edit_recovery.json');assert not receipt.exists()
original='tools/freeze_E664_stages.py';candidate='tools/freeze_E664_stages_preparation_dependency_candidate.py'
dump(receipt,dict(utc=datetime.now(timezone.utc).isoformat(),original_freezer_restored_exact_frozen_hash=True,original_sha256=sha(original),candidate_edit_preserved=candidate,candidate_sha256=sha(candidate),reason='Unexecuted preparation dependency-list edit touched an already qualified freezer; preserve candidate and restore exact bytes, use separate additive preparation freezer',no_qualification_or_outcome_rerun=True,no_physical_error=True))
paths=['tools/prepare_E664_cases.py','tools/verify_E664_input.py','tools/run_E664_extensions.py','tools/verify_E664_extensions.py','tools/run_E664_predictions.py','tools/verify_and_score_E664_predictions.py','src/statistics/observed_crib_recovery.py','results/E664/v1/QUALIFICATION/independent_qualification_audit.json','tools/freeze_E664_preparation_code_v2.py',candidate,receipt.as_posix()]
p=Path('data/metadata/E664_preparation_code_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},additive_reader_dependency=True))

