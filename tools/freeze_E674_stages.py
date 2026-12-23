from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E674_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':paths=['src/corpus/copiale_event_alignment.py','tests/test_copiale_event_alignment.py','tools/E674_independent_events.py','tools/E674_candidates.py','tools/run_E674_qualification.py','tools/verify_E674_qualification.py','tools/run_E674_source.py','tools/verify_E674_source.py','tools/freeze_E674_stages.py']
elif stage in ['qualification','source']:
    verify_bindings(load('data/metadata/E674_code_freeze.json')['bindings']);check_guard('E674_EVENT_ALIGNMENT_QUALIFICATION' if stage=='qualification' else 'E674_AUTHENTIC_EVENT_ALIGNMENT');paths=[p.as_posix() for p in Path('results/E674/v1/'+stage.upper()).iterdir() if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E674_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths}))
