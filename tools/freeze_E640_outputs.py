from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E640_'+n+'.json')['bindings'])
check_guard('E640_SOURCEFREE_REFUTATION_QUALIFICATION');paths=[q.as_posix() for q in Path('results/E640/v1').rglob('*') if q.is_file()];p=Path('data/metadata/E640_output_freeze.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_independent_proof_audit=True))
