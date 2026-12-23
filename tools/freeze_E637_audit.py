from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','output_freeze']:verify_bindings(load('data/metadata/E637_'+n+'.json')['bindings'])
check_guard('E637_SOURCEFREE_SPARSE_QUALIFICATION');paths=['tools/verify_E637_sparse_qualification.py','tools/freeze_E637_audit.py','data/metadata/E637_teacher_schema_preview_deviation.json'];p=Path('data/metadata/E637_audit_method_freeze.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_independent_audit=True,teacher_preview_deviation_preserved=True))
