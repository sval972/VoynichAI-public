from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
cfg=load('data/metadata/E686_preregistration.json');verify_bindings(cfg['bindings']);stage=sys.argv[1]
if stage=='preparation_code':
    paths=['src/corpus/fixed_leaf_quadrants.py','tests/test_fixed_leaf_quadrants.py','tools/prepare_E686_fixed_views.py','tools/freeze_E686_views.py']
    for p in paths:ast.parse(Path(p).read_text(encoding='utf8'))
elif stage=='view_output':
    check_guard('E686_FIXED_QUADRANT_PREPARATION');paths=[p.as_posix() for p in Path('results/E686/v1/VIEWS').iterdir() if p.is_file()]+['data/raw/external_herbals/E686_LJS62_f1r/receipt.json']
else:raise ValueError(stage)
dest=Path('data/metadata/E686_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},before_visual_observation=True))
