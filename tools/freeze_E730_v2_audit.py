from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
for label,paths in [('output_v2',[p.as_posix() for p in Path('results/E730/v2').rglob('*') if p.is_file()]),('audit_code',['tools/audit_E730_compiler.py','tools/freeze_E730_v2_audit.py'])]:
    p=Path('data/metadata/E730_'+label+'_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths}))
