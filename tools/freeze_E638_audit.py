from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','schema_amendment_v2','input_freeze_v2','output_freeze_v2']:verify_bindings(load('data/metadata/E638_'+n+'.json')['bindings'])
for tag in ['E638_ANSWERFREE_CONTROL_PREPARATION_V2','E638_BLIND_SPARSE_CONTROL_CURRICULUM_V2']:check_guard(tag)
paths=['tools/verify_E638_sparse_controls.py','tools/freeze_E638_audit.py'];p=Path('data/metadata/E638_audit_method_freeze.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_independent_audit=True,no_fresh_search_changes=True))
