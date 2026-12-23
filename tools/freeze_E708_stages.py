from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E708_preregistration.json')['bindings']);stage=sys.argv[1]
if stage=='qualification_code':paths=['src/statistics/partial_map_consensus.py','tests/test_partial_map_consensus.py','tools/E708_full_completion_oracle.py','tools/run_E708_consensus_qualification.py','tools/freeze_E708_stages.py']
elif stage=='qualification_output':
    verify_bindings(load('data/metadata/E708_qualification_code_freeze.json')['bindings']);check_guard('E708_PARTIAL_MAP_CONSENSUS_QUALIFICATION');paths=[p.as_posix() for p in Path('results/E708/v1/QUALIFICATION').iterdir() if p.is_file()]
else:raise ValueError(stage)
for p in paths:
    if p.endswith('.py'):ast.parse(Path(p).read_text(encoding='utf8'))
dest=Path('data/metadata/E708_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={f:sha(f) for f in paths},before_selected_source_values=True));print(dict(stage=stage,files=len(paths)))
