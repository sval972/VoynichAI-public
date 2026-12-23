from pathlib import Path
import sys
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E645_output_freeze.json')['bindings'])
g=load('logs/storage_resume_2026_10_03/E645_INDEPENDENT_V012_AUDIT_guard.json');assert g['worker_returncode']==1 and not g['storage_events']
paths=['tools/verify_E645_paper_v2.py','tools/verify_E645_paper.py','logs/storage_resume_2026_10_03/E645_INDEPENDENT_V012_AUDIT.log','logs/storage_resume_2026_10_03/E645_INDEPENDENT_V012_AUDIT_guard.json']
p=Path('data/metadata/E645_editorial_audit_amendment_v2.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),reason='Original token regex captures exclusions/4 as numeric display; slash is a prose separator, value4 remains source-correct. V2 extracts digit display and normalizes whitespace for phrase checks. No prose/source/value regeneration.',before_v2_audit=True,bindings={x:sha(x) for x in paths}))
