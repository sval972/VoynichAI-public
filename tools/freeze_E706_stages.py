from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E706_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='build_code':paths=['tools/build_E706_paper.py','tools/freeze_E706_stages.py','papers/templates/E706_v014_template.md']
elif stage=='output':
    check_guard('E706_V014_BUILD_V1');verify_bindings(load('data/metadata/E706_build_code_freeze.json')['bindings'])
    paths=[p.as_posix() for parent in ['results/E706/v1','papers/component_cipher_controls/v0.14'] for p in Path(parent).iterdir() if p.is_file()]
elif stage=='audit_code':paths=['tools/verify_E706_internal_paper.py']
else:raise ValueError(stage)
for p in paths:
    if p.endswith('.py'):ast.parse(Path(p).read_text(encoding='utf8'))
dest=Path('data/metadata/E706_'+stage+'_freeze.json');assert not dest.exists()
dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},retrospective=True))
print(dict(stage=stage,bound_files=len(paths)))
