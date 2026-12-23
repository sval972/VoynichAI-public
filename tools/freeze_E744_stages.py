from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['src/statistics/relaxed_key_domains.py','src/statistics/pruned_key_junction.py','src/statistics/unknown_key_junction.py','src/statistics/inverse_word_junction.py','tests/test_relaxed_key_domains.py','tools/E744_cases.py','tools/run_E744_domain_qualification.py','tools/prepare_E744_filtered_solver.py','data/metadata/E744_solver_copy_receipt.json','tools/freeze_E744_stages.py']
elif stage=='output':paths=[p.as_posix() for p in Path('results/E744/v1').iterdir() if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E744_domain_qualification.py']
else:raise ValueError(stage)
p=Path('data/metadata/E744_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={q:sha(q) for q in paths}))
