from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E691_output_freeze.json')['bindings']);g=load('logs/storage_resume_2026_10_03/E691_INTERNAL_V013_INDEPENDENT_AUDIT_guard.json');assert g['worker_returncode']==1 and not g['storage_events'];paths=['tools/verify_E691_internal_paper_v2.py','tools/freeze_E691_editorial_repair.py','experiments/E691_EDITORIAL_PREDICATE_REPAIR.md','logs/storage_resume_2026_10_03/E691_INTERNAL_V013_INDEPENDENT_AUDIT.log','logs/storage_resume_2026_10_03/E691_INTERNAL_V013_INDEPENDENT_AUDIT_guard.json'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths if p.endswith('.py')];dest=Path('data/metadata/E691_editorial_scope_repair_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},frozen_manuscript_and_claims_unchanged=True,repair='Two literal editorial predicates matched to existing explicit scope wording'))
