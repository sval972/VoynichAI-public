from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
source='data/raw/external_herbals/LR083_catalogues/collection/body.bin';t=Path(source).read_text(encoding='utf8');urls={}
for name,relative in [('catalogue','/Data/0001/html/ljs62.html'),('tei','/Data/0001/ljs62/data/ljs62_TEI.xml')]:
    assert 'href="'+relative+'"' in t;urls[name]='https://openn.library.upenn.edu'+relative
paths=[source,'literature/notes/LR084_LJS62_metadata_scope.md','tools/acquire_LR084_LJS62_metadata.py','tools/freeze_LR084_delivery.py']
for p in paths:
    if p.endswith('.py'):ast.parse(Path(p).read_text(encoding='utf8'))
dest=Path('data/metadata/LR084_metadata_delivery_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},selected_urls=urls,before_first_delivery=True,no_images=True))
