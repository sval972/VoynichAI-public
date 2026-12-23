from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for name in ['preregistration','input_freeze']:verify_bindings(load('data/metadata/E623_'+name+'.json')['bindings'])
for tag in ['E623_BLIND_UNION_PREPARATION','E623_FRESH_CUSTOM','E623_FRESH_SYMBOLIC_ORDINARY','E623_FRESH_SYMBOLIC_FORMAL_UD']:check_guard(tag)
target=Path('data/metadata/E623_output_freeze.json');assert not target.exists();paths=[x.as_posix() for x in Path('results/E623/v1').rglob('*') if x.is_file()];dump(target,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_independent_literal_constructive_and_inherited_blind_audit=True,bindings={x:sha(x) for x in paths}))
