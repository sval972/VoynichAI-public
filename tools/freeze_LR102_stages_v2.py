"""Additive complete freeze for amended extractor and actual reading artifacts."""
from pathlib import Path
from datetime import datetime, timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
stage=sys.argv[1]
if stage=='output':
    roots=['results/LR102/v1','data/processed/LR102_paper_text_v3','data/processed/LR102_paper_readability','data/processed/LR102_paper_renders','literature/raw/LR102','data/raw/external_methods/LR102']
    paths=[p.as_posix() for root in roots for p in Path(root).rglob('*') if p.is_file()]
elif stage=='audit_code':paths=['tools/audit_LR102_paper.py','tools/freeze_LR102_stages_v2.py']
else:raise ValueError(stage)
dest=Path(f'data/metadata/LR102_{stage}_freeze_v2.json');assert not dest.exists()
dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in sorted(paths)},additive_amendment=True,does_not_rewrite_original_freezer=True))
