from pathlib import Path
from datetime import datetime,timezone
import sys,shutil
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,load,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E578_preregistration.json')['bindings']);verify_bindings(load('data/metadata/E578_output_freeze.json')['bindings']);guard=load('logs/storage_resume_2026_10_03/E578_INDEPENDENT_CONNECTED_KNOWN_AUDIT_guard.json');assert guard['worker_returncode']==1 and not guard['storage_events'] and guard['stop_reason'] is None
target=Path('tools/E578_independent_word_relations.py');assert not target.exists();shutil.copyfile('tools/E574_independent_word_relations.py',target);assert sha(target)==sha('tools/E574_independent_word_relations.py')
paths=['tools/bind_E578_audit_import_recovery.py','tools/verify_E578_known_import_recovery.py','tools/E578_independent_word_relations.py','tools/E574_independent_word_relations.py','tools/verify_E578_known.py','logs/storage_resume_2026_10_03/E578_INDEPENDENT_CONNECTED_KNOWN_AUDIT.log','logs/storage_resume_2026_10_03/E578_INDEPENDENT_CONNECTED_KNOWN_AUDIT_guard.json']
binding=Path('data/metadata/E578_audit_import_recovery.json');assert not binding.exists();dump(binding,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_corrective_audit_execution=True,bindings={s:sha(s) for s in paths},cause='Disclosed pipeline experiment-name substitution also renamed the oracle import, but no module existed at that name',recovery='Byte-identical local copy at expected import path; unchanged registered audit and inference outputs',original_audit_failed_before_checks=True,qualified_oracle_bytes_unchanged=True))
