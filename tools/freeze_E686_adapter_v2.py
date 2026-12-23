from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/E686_preparation_code_freeze.json')['bindings']);g=load('logs/storage_resume_2026_10_03/E686_FIXED_QUADRANT_PREPARATION_guard.json');assert g['worker_returncode']==1 and g['storage_events']==[] and g['stop_reason'] is None
frames=load('results/E686/v1/all_tiff_frame_metadata.json');assert frames[0]['dimensions']==[5598,6987] and frames[0]['mode']=='RGB' and len(frames)==2
paths=['tools/prepare_E686_fixed_views_v2.py','tools/freeze_E686_adapter_v2.py','experiments/E686_TIFF_FRAME_ADAPTER_REPAIR.md','results/E686/v1/all_tiff_frame_metadata.json','results/E686/v1/decoded_metadata_after_failed_mode_guard.json','logs/storage_resume_2026_10_03/E686_FIXED_QUADRANT_PREPARATION.log','logs/storage_resume_2026_10_03/E686_FIXED_QUADRANT_PREPARATION_guard.json']
for p in paths:
    if p.endswith('.py'):ast.parse(Path(p).read_text(encoding='utf8'))
dest=Path('data/metadata/E686_adapter_v2_freeze.json');assert not dest.exists();dump(dest,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={p:sha(p) for p in paths},before_any_pixel_view=True,selected_frame=0))
