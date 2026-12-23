from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for x in ['preregistration','input_freeze']:verify_bindings(load('data/metadata/E611_'+x+'.json')['bindings'])
for tag in ['E611_EIGHTEEN_INPUT_PREPARATION_V2','E611_EIGHTEEN_ORDINARY','E611_EIGHTEEN_FORMAL_UD']:check_guard(tag)
out=Path('results/E611/v1');paths=[x.as_posix() for x in out.rglob('*') if x.is_file()];p=Path('data/metadata/E611_output_freeze.json');assert not p.exists();dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_eighteen_observation_audit=True,bindings={x:sha(x) for x in paths}))
