from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E692_qualification_freeze.json')['bindings']);stage=sys.argv[1]
if stage=='code':paths=['tools/run_E692_fixed_examples.py','tools/freeze_E692_examples.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage=='output':
    verify_bindings(load('data/metadata/E692_examples_code_freeze.json')['bindings']);check_guard('E692_MATERIALIZED_FIXED_FIXTURE_EXAMPLES');paths=[p.as_posix() for p in Path('results/E692/v1/EXAMPLES').iterdir() if p.is_file()]
else:raise ValueError(stage)
dest=Path('data/metadata/E692_examples_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},already_specified_artificial_fixtures=True,not_new_confirmation=True))
