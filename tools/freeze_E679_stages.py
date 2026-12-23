from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E679_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['src/corpus/font_outline_identity.py','tests/test_font_outline_identity.py','tools/run_E679_qualification.py','tools/freeze_E679_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage=='qualification':
    verify_bindings(load('data/metadata/E679_code_freeze.json')['bindings']);check_guard('E679_OUTLINE_IDENTITY_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E679/v1/QUALIFICATION').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E679_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_actual_source_font_analysis=True))
