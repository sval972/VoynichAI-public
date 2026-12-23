from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['tools/acquire_LR102_paper.py','tools/extract_LR102_paper.py','tools/freeze_LR102_stages.py']
elif stage=='output':paths=[p.as_posix() for root in ['results/LR102/v1','data/processed/LR102_paper_text','data/processed/LR102_paper_renders'] for p in Path(root).rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_LR102_paper.py']
else:raise ValueError(stage)
dest=Path('data/metadata/LR102_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths}))
