from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','input_freeze']:verify_bindings(load('data/metadata/E639_'+n+'.json')['bindings'])
for tag in ['E639_INDEPENDENT_ORACLE_QUALIFICATION','E639_ANSWERFREE_NATIVE_PREPARATION','E639_FRESH_NATIVE_SPARSE_SEARCH']:check_guard(tag)
paths=[q.as_posix() for q in Path('results/E639/v1').rglob('*') if q.is_file()];p=Path('data/metadata/E639_output_freeze.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_independent_audit_and_old_key_comparison=True))
