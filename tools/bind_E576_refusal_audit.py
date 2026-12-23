from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
paths=['tools/verify_E576_refusal.py','tools/bind_E576_refusal_audit.py','data/metadata/E576_preregistration.json','results/E576/v1/fixtures.stderr.txt','logs/storage_resume_2026_10_03/E576_ORACLE_QUALIFICATION_AND_INPUT_PREPARATION.log','logs/storage_resume_2026_10_03/E576_ORACLE_QUALIFICATION_AND_INPUT_PREPARATION_guard.json']
target=Path('data/metadata/E576_refusal_audit_binding.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),after_observed_registered_selection_refusal_before_independent_reconstruction=True,bindings={s:sha(s) for s in paths},no_new_source_selection_or_inference=True))
