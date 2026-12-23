from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for name in ['preregistration','code_freeze','setup_repair_freeze_v2']:verify_bindings(load('data/metadata/E656_'+name+'.json')['bindings'])
check_guard('E656_TRAIN_SHORT_CONTEXT_AUDIT_V2')
p=Path('data/metadata/E656_output_freeze.json');assert not p.exists()
dump(p,dict(bindings={p.as_posix():sha(p) for p in Path('results/E656/v1').rglob('*') if p.is_file()}))

