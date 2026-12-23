from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['src/statistics/fixed_word_junction.py','src/corpus/annotation_consistency_input.py','tests/test_fixed_word_junction.py','tests/test_annotation_consistency_input.py','tests/test_complete_block_readiness.py','tools/run_E732_consistency.py','tools/freeze_E732_stages.py']
elif stage=='output':paths=[p.as_posix() for p in Path('results/E732/v1').rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E732_consistency.py']
else:raise ValueError(stage)
p=Path('data/metadata/E732_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths}))
