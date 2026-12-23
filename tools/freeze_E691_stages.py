from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E691_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='build_code':
    paths=['tools/build_E691_paper.py','tools/freeze_E691_stages.py','papers/templates/E691_v013_template.md'];ast.parse(Path(paths[0]).read_text(encoding='utf8'))
elif stage=='output':
    verify_bindings(load('data/metadata/E691_build_code_freeze.json')['bindings']);check_guard('E691_INTERNAL_V013_SOURCE_BOUND_BUILD');paths=[p.as_posix() for parent in ['results/E691/v1','papers/component_cipher_controls/v0.13'] for p in Path(parent).iterdir() if p.is_file()]
else:raise ValueError(stage)
dest=Path('data/metadata/E691_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},retrospective_synthesis_not_fresh_evaluation=True))
