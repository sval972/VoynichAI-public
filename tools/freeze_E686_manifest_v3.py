from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E686_adapter_v2_freeze.json')['bindings']);g=load('logs/storage_resume_2026_10_03/E686_FIXED_QUADRANT_PREPARATION_V2_guard.json');assert g['worker_returncode']==1 and not g['storage_events'];log=Path('logs/storage_resume_2026_10_03/E686_FIXED_QUADRANT_PREPARATION_V2.log').read_text();assert 'IFDRational is not JSON serializable' in log
paths=['tools/finalize_E686_view_manifest_v3.py','tools/freeze_E686_manifest_v3.py','experiments/E686_FRAME_METADATA_CLARIFICATION.md','logs/storage_resume_2026_10_03/E686_FIXED_QUADRANT_PREPARATION_V2.log','logs/storage_resume_2026_10_03/E686_FIXED_QUADRANT_PREPARATION_V2_guard.json']+[p.as_posix() for p in Path('results/E686/v1/VIEWS_V2').glob('*.png')];assert len(paths)==10
for p in paths:
    if p.endswith('.py'):ast.parse(Path(p).read_text(encoding='utf8'))
dest=Path('data/metadata/E686_manifest_v3_repair_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},repair='Preserve all V2 PNG pixels; independently verify them and serialize exact TIFF DPI rationals',before_any_visual_observation=True,scientific_selection_and_views_unchanged=True))
