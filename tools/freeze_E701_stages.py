from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E701_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['src/statistics/space_aware_key_search.py','tests/test_space_aware_key_search.py','tools/E701_independent_matrix_prior.py','tools/E701_independent_space_replay.py','tools/run_E701_space_search_qualification.py','tools/freeze_E701_stages.py','tools/E700_fraction_grid_oracle.py','tools/E696_independent_search.py','src/statistics/soft_boundary_prior_v2.py','src/statistics/exact_char_prior.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage=='output':
    verify_bindings(load('data/metadata/E701_code_freeze.json')['bindings']);check_guard('E701_SOURCEFREE_SPACE_SEARCH_AND_MATRIX_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E701/v1/QUALIFICATION').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E701_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={s:sha(s) for s in paths},sourcefree_only=True))
