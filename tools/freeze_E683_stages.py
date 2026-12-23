from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E683_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['src/corpus/supplied_reader_job.py','tests/test_supplied_reader_job.py','tools/run_E683_qualification.py','tools/freeze_E683_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage=='qualification':
    verify_bindings(load('data/metadata/E683_code_freeze.json')['bindings']);check_guard('E683_PARAMETERIZED_JOB_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E683/v1/QUALIFICATION').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E683_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_conditional_corpus_reader_or_targets=True))
