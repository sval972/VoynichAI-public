from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E677_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['src/corpus/author_line_manifest.py','tests/test_author_line_manifest.py','tools/run_E677_qualification.py','tools/freeze_E677_stages.py']
    for p in paths:ast.parse(Path(p).read_text(encoding='utf8'))
elif stage=='qualification':
    verify_bindings(load('data/metadata/E677_code_freeze.json')['bindings']);check_guard('E677_MANIFEST_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E677/v1/QUALIFICATION').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E677_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_source_comparison=True))
