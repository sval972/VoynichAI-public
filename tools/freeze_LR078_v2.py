from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/LR078_unpadded_key_amendment_v2.json')['bindings']);stage=sys.argv[1]
if stage=='method':paths=['src/corpus/openiti_version_metadata_blocks_v2.py','tests/test_openiti_version_metadata_blocks_v2.py','tools/run_LR078_review_v2.py','tools/verify_LR078_review_v2.py','tools/freeze_LR078_v2.py']
elif stage=='output':
    verify_bindings(load('data/metadata/LR078_method_v2_freeze.json')['bindings']);check_guard('LR078_LITERAL_METADATA_REVIEW_V2');paths=[p.as_posix() for p in Path('results/LR078/v2').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/LR078_'+stage+'_v2_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),stage=stage,bindings={x:sha(x) for x in paths}))
