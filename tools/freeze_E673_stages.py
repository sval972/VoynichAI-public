from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E673_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':paths=['src/corpus/copiale_format.py','tests/test_copiale_format.py','tools/E673_independent_format.py','tools/E673_candidates.py','tools/run_E673_qualification.py','tools/verify_E673_qualification.py','tools/run_E673_sources.py','tools/verify_E673_sources.py','tools/freeze_E673_stages.py']
elif stage in ['qualification','source']:
    verify_bindings(load('data/metadata/E673_code_freeze.json')['bindings']);check_guard('E673_AUTHENTIC_FORMAT_QUALIFICATION' if stage=='qualification' else 'E673_AUTHENTIC_SOURCE_FORMAT');paths=[p.as_posix() for p in Path('results/E673/v1/'+stage.upper()).iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E673_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths}))
