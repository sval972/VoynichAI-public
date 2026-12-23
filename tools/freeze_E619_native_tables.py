from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','input_freeze']:verify_bindings(load('data/metadata/E619_'+n+'.json')['bindings'])
check_guard('E619_NATIVE_SHARED_TABLES');target=Path('data/metadata/E619_output_freeze.json');assert not target.exists();paths=[x.as_posix() for x in Path('results/E619/v1').rglob('*') if x.is_file()];dump(target,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_native_literal_and_independent_LIA_audit=True,bindings={x:sha(x) for x in paths}))
