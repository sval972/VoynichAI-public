from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='build_code':paths=['tools/build_E742_paper.py','tools/freeze_E742_stages.py','papers/templates/E742_v015_template.md']
elif stage=='output':paths=[p.as_posix() for root in [Path('results/E742/v1'),Path('papers/component_cipher_controls/v0.15')] for p in root.iterdir() if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_E742_paper.py']
else:raise ValueError(stage)
for path in paths:
    if path.endswith('.py'):ast.parse(Path(path).read_text(encoding='utf8'))
p=Path('data/metadata/E742_'+stage+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),retrospective=True,bindings={q:sha(q) for q in paths}))
