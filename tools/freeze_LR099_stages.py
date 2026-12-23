from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['src/corpus/xml_trace.py','tests/test_xml_trace.py','tools/run_LR099_api_definition.py','tools/freeze_LR099_stages.py']
elif stage=='output':paths=[p.as_posix() for root in ['data/raw/external_metadata/LR099','results/LR099/v1'] for p in Path(root).rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_LR099_api_definition.py']
else:raise ValueError(stage)
dest=Path('data/metadata/LR099_'+stage+'_freeze.json');assert not dest.exists()
dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in sorted(paths)}))
