from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='build_code':paths=['tools/build_E750_paper.py','tools/freeze_E750_stages.py','papers/templates/E750_v016_template.md']
elif stage=='output':paths=[p.as_posix() for root in (Path('results/E750/v1'),Path('papers/component_cipher_controls/v0.16')) for p in root.rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E750_paper.py']
else:raise ValueError(stage)
p=Path('data/metadata/E750_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},no_new_experiment=True))
