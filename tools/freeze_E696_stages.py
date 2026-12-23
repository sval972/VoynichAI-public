from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','float_policy_binding']:verify_bindings(load('data/metadata/E696_'+n+'.json')['bindings'])
stage=sys.argv[1]
if stage=='code':
    paths=['src/statistics/unanchored_literal_search.py','tests/test_unanchored_literal_search.py','tools/E696_independent_search.py','tools/run_E696_sourcefree_search_qualification.py','tools/freeze_E696_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage=='output':
    verify_bindings(load('data/metadata/E696_code_freeze.json')['bindings']);check_guard('E696_SOURCEFREE_UNANCHORED_SEARCH_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E696/v1/QUALIFICATION').iterdir() if p.is_file()]
else:raise ValueError(stage)
dest=Path('data/metadata/E696_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},stage=stage,sourcefree_only=True))
