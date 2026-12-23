from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
old=load('data/metadata/E581_input_freeze.json');verify_bindings(old['bindings']);manifest=load('results/E581/report_artifact_manifest.json');assert sha('data/metadata/E581_input_freeze.json')==manifest['hashes']['data/metadata/E581_input_freeze.json'];paths=['data/metadata/E581_input_freeze.json','results/E581/report_artifact_manifest.json','tools/bind_E584_prior_unknown_references.py','tools/verify_E584_with_bound_prior_references.py','tools/verify_E584_smt_transfer.py']+[p for p in old['bindings'] if '/audit_references/' in p];target=Path('data/metadata/E584_prior_unknown_reference_binding.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_known_audit=True,bindings={s:sha(s) for s in paths},reason='Explicitly bind the original old-UNKNOWN stratification files used only for audit, with original E581 freeze/manifest agreement',no_question_or_outcome_change=True))
