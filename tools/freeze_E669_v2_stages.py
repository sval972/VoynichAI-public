from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','provenance_freeze','amendment_v2']:verify_bindings(load('data/metadata/E669_'+n+'.json')['bindings'])
stage=sys.argv[1]
if stage=='code_v2':paths=['src/corpus/local_evidence_v2.py','tests/test_local_evidence_v2.py','tools/run_E669_descriptors_v2.py','tools/verify_E669_descriptors_v2.py','tools/freeze_E669_v2_stages.py']
elif stage=='descriptors_v2':
    verify_bindings(load('data/metadata/E669_code_v2_freeze.json')['bindings']);check_guard('E669_CORRECTED_DESCRIPTORS');paths=[p.as_posix() for p in Path('results/E669/v2/DESCRIPTORS').iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E669_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths}))
