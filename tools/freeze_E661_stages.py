from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E661_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='code':paths=['src/statistics/repeated_word_contexts.py','tests/test_repeated_word_contexts.py','tools/run_E661_context_audit.py','tools/verify_E661_contexts.py','tools/freeze_E661_stages.py']
elif stage=='output':
    verify_bindings(load('data/metadata/E661_code_freeze.json')['bindings']);check_guard('E661_ALL_REPEATED_CONTEXT_AUDIT');paths=[p.as_posix() for p in Path('results/E661/v1').rglob('*') if p.is_file()]
else:raise ValueError(stage)
p=Path('data/metadata/E661_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths}))

