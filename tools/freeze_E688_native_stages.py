from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E688_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='native_code':
    verify_bindings(load('data/metadata/E688_qualification_freeze.json')['bindings']);paths=['tools/prepare_E688_native_shape_questions.py','tools/run_E688_native_shape_coverage.py','tools/freeze_E688_native_stages.py']
elif stage=='native_input':
    verify_bindings(load('data/metadata/E688_native_code_freeze.json')['bindings']);check_guard('E688_ALL_NATIVE_CARRY_SHAPE_QUESTIONS');paths=[p.as_posix() for p in Path('results/E688/v1/INPUT').iterdir() if p.is_file()]
elif stage=='native_output':
    verify_bindings(load('data/metadata/E688_native_input_freeze.json')['bindings']);check_guard('E688_CARRY_COPY_REPEATED_TYPE_COVERAGE');paths=[p.as_posix() for p in Path('results/E688/v1/ANALYSIS').iterdir() if p.is_file()]
else:raise ValueError(stage)
for p in paths:
    if p.endswith('.py'):ast.parse(Path(p).read_text(encoding='utf8'))
dest=Path('data/metadata/E688_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},all_candidates_not_selected_for_result=True))
