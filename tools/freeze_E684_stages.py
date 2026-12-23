from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E684_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['src/statistics/exact_char_prior.py','src/statistics/finite_prior_reader.py','tests/test_exact_prior_reader.py','tools/E684_independent_prior.py','tools/run_E684_qualification.py','tools/freeze_E684_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage=='qualification':
    verify_bindings(load('data/metadata/E684_code_freeze.json')['bindings']);check_guard('E684_EXACT_PRIOR_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E684/v1/QUALIFICATION').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E684_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_real_prior_training_or_decoding=True))
