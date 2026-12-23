from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E695_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['src/statistics/anchored_literal_prior.py','tests/test_anchored_literal_prior.py','tools/E695_independent_literal_oracle.py','tools/run_E695_sourcefree_qualification.py','tools/freeze_E695_qualification_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage=='output':
    verify_bindings(load('data/metadata/E695_qualification_code_freeze.json')['bindings']);check_guard('E695_SOURCEFREE_LITERAL_PRIOR_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E695/v1/QUALIFICATION').iterdir() if p.is_file()]
else:raise ValueError(stage)
dest=Path('data/metadata/E695_qualification_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},before_new_source_windows=True))
