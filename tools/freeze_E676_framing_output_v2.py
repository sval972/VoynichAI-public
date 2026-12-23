from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','framing_freeze','syntax_repair_v2']:verify_bindings(load('data/metadata/E676_'+n+'.json')['bindings'])
check_guard('E676_DOCUMENTARY_TABLE_FRAMING_V2');paths=['tools/freeze_E676_framing_output_v2.py']+[p.as_posix() for p in Path('results/E676/v1/FRAMING').iterdir() if p.is_file()];p=Path('data/metadata/E676_framing_output_v2_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_visual_table_cell_association=True))
