from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='code':paths=['src/corpus/iiif_manifest_metadata.py','tests/test_iiif_manifest_metadata.py','tools/run_LR094_manifest_metadata.py','tools/freeze_LR094_stages.py']
elif stage=='output':paths=[p.as_posix() for root in ['results/LR094/v1','data/raw/external_metadata/LR094'] for p in Path(root).rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_LR094_manifest_metadata.py']
else:raise ValueError(stage)
dest=Path('data/metadata/LR094_'+stage+'_freeze.json');assert not dest.exists()
dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in sorted(paths)}))
