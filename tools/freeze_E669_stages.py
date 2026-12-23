from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E669_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':paths=['src/corpus/local_evidence.py','tests/test_local_evidence.py','tools/E669_inventory_tables.py','tools/run_E669_provenance.py','tools/verify_E669_provenance.py','tools/freeze_E669_stages.py']
elif stage=='provenance':
    verify_bindings(load('data/metadata/E669_code_freeze.json')['bindings']);check_guard('E669_ALL_TRAIN_PROVENANCE');paths=[p.as_posix() for p in Path('results/E669/v1/PROVENANCE').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E669_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths}))
