from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E692_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':
    paths=['src/statistics/joint_stream_key.py','tools/E692_exhaustive_stream_oracle.py','tests/test_joint_stream_key.py','tools/run_E692_joint_stream_qualification.py','tools/freeze_E692_stages.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths]
elif stage=='qualification':
    verify_bindings(load('data/metadata/E692_code_freeze.json')['bindings']);check_guard('E692_EXACT_JOINT_KEY_SEGMENTATION_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E692/v1/QUALIFICATION').iterdir() if p.is_file()]
else:raise ValueError(stage)
dest=Path('data/metadata/E692_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},sourcefree_only=True))
