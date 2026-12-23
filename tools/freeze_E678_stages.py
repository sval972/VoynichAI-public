from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E678_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['src/corpus/supplied_context_lattice.py','tests/test_supplied_context_lattice.py','tools/E678_independent_supplied.py','tools/run_E678_qualification.py','tools/freeze_E678_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage=='qualification':
    verify_bindings(load('data/metadata/E678_code_freeze.json')['bindings']);check_guard('E678_SUPPLIED_READER_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E678/v1/QUALIFICATION').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E678_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_corpus_or_target_evaluation=True))
