from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E642_preregistration.json')['bindings']);check_guard('E642_CHILD_EVIDENCE_CONSOLIDATION');paths=['tools/verify_E642_consolidated_evidence.py','tools/freeze_E642_consolidation_audit.py','results/E642/v1/NATIVE/independent_certificate_replay_audit.json','results/E642/v1/NATIVE/verified_replay_certificates.json']+[q.as_posix() for q in Path('results/E642/v1/CONSOLIDATED').iterdir() if q.is_file()];p=Path('data/metadata/E642_consolidation_audit_method_freeze.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_independent_consolidation_audit=True,planned_no_source_or_scope_change=True))
