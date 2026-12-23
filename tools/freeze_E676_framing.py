from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E676_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    verify_bindings(load('data/metadata/LR080_framing_v2_freeze.json')['bindings']);paths=['tools/frame_E676_paper_tables.py','tools/freeze_E676_framing.py'];name='framing'
elif stage=='output':
    verify_bindings(load('data/metadata/E676_framing_freeze.json')['bindings']);check_guard('E676_DOCUMENTARY_TABLE_FRAMING');paths=[p.as_posix() for p in Path('results/E676/v1/FRAMING').iterdir() if p.is_file()];name='framing_output'
else:raise ValueError(stage)
p=Path('data/metadata/E676_'+name+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_table_association=True))
