from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['tools/E717_claim_specs.py','tools/build_E717_boundary_v02.py','tools/prepare_E717_manuscript_template.py','experiments/E717_manuscript_template_v02.md','tools/freeze_E717_stages.py']
elif stage=='output':paths=[p.as_posix() for root in ['results/E717/v1','papers/boundary_prediction/v0.2'] for p in Path(root).rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E717_boundary_v02.py']
else:raise ValueError(stage)
dest=Path('data/metadata/E717_'+stage+'_freeze.json');assert not dest.exists()
dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in sorted(paths)}))
