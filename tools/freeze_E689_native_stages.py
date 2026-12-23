from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E689_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='native_code':
    verify_bindings(load('data/metadata/E689_qualification_freeze.json')['bindings']);paths=['tools/prepare_E689_native_role_questions.py','tools/run_E689_native_role_unions.py','tools/freeze_E689_native_stages.py']
elif stage=='native_input':
    verify_bindings(load('data/metadata/E689_native_code_freeze.json')['bindings']);check_guard('E689_ALL_NULL_COPY_ROLE_QUESTIONS');paths=[p.as_posix() for p in Path('results/E689/v1/INPUT').iterdir() if p.is_file()]
elif stage=='native_output':
    verify_bindings(load('data/metadata/E689_native_input_freeze.json')['bindings']);check_guard('E689_NULL_COPY_EXISTENTIAL_ROLE_UNIONS');paths=[p.as_posix() for p in Path('results/E689/v1/ANALYSIS').iterdir() if p.is_file()]
else:raise ValueError(stage)
for p in paths:
    if p.endswith('.py'):ast.parse(Path(p).read_text(encoding='utf8'))
dest=Path('data/metadata/E689_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},all_null_and_multiple_copy_assignments_preserved=True))
