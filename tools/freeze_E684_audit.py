from pathlib import Path
from datetime import datetime, timezone
import sys, ast
sys.path.insert(0, str(Path.cwd()))
from tools.run_positional_inventory import load, dump, sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for p in Path('data/metadata').glob('E684*.json'):
    d=load(p)
    if 'bindings' in d: verify_bindings(d['bindings'])
paths=['tools/E684_reverse_prior_oracle.py','tools/verify_E684_training_and_predictions.py','tools/freeze_E684_audit.py']
for p in paths: ast.parse(Path(p).read_text(encoding='utf8'))
dest=Path('data/metadata/E684_audit_code_freeze.json');assert not dest.exists()
dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},after_predictions_and_evaluation_frozen=True))
