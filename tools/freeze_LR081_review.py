from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/LR081_preregistration.json')['bindings']);paths=[p.as_posix() for p in sorted(Path('results/LR081/v1/WEB').glob('*.json'))];assert len(paths)==5
p=Path('data/metadata/LR081_review_output_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},web_representations_not_original_file_bytes=True,all_opens_and_finds_budget_closed=True,unused_optional_query_closed=True))
