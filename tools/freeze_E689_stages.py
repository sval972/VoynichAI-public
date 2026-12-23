from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E689_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['src/statistics/nullable_copy_shapes.py','tools/E689_independent_nullable.py','tests/test_nullable_copy_shapes.py','tools/run_E689_nullable_teacher_controls.py','tools/freeze_E689_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage=='qualification':
    verify_bindings(load('data/metadata/E689_code_freeze.json')['bindings']);check_guard('E689_NULLABLE_MULTICOPY_TEACHER_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E689/v1/QUALIFICATION').iterdir() if p.is_file()]
else:raise ValueError(stage)
dest=Path('data/metadata/E689_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},before_native_nullable_role_neighbors=True))
