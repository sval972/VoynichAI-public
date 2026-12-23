from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['src/imaging/approved_page_extraction.py','tests/test_approved_page_extraction.py','tools/prepare_E722_retained_view.py','tools/freeze_E722_stages.py']
elif stage=='output':paths=[p.as_posix() for p in Path('results/E722/v1').rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E722_retained_role.py']
else:raise ValueError(stage)
dest=Path('data/metadata/E722_'+stage+'_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths}))
