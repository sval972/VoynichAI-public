from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
p=Path('data/metadata/E735_evaluator_freeze.json');assert not p.exists()
dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),before_reference_comparison=True,bindings={q:sha(q) for q in ['tools/evaluate_E735_key_search.py','tools/freeze_E735_evaluator.py']}))
