from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E676_association_v2_code_freeze.json')['bindings']);check_guard('E676_CELL_ASSOCIATION_V2')
paths=[p.as_posix() for p in Path('results/E676/v1/ASSOCIATION_V2').iterdir() if p.is_file()];p=Path('data/metadata/E676_association_v2_output_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_independent_audit=True,no_answer_fitting=True))
