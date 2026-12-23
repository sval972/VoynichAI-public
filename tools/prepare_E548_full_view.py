from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.imaging.exact_tiff_crop import validate_box,context_box
p=load('data/metadata/E548_preregistration.json');verify_bindings(p['bindings']);check_guard('E547_EXACT_PRIMARY_F1R_ACQUISITION')
assert sha(p['primary_path'])==p['primary_SHA256']
for route in p['routes']:
    assert list(context_box(route['core'],*p['dimensions']))==route['context']
    assert list(validate_box(route['context'],*p['dimensions']))==route['context']
fixture=np.arange(18,dtype=np.uint8).reshape(2,3,3);display=np.repeat(np.repeat(fixture,4,axis=0),4,axis=1)
for y in range(8):
    for x in range(12):assert np.array_equal(display[y,x],fixture[y//4,x//4])
out=Path('results/E548/v1');out.mkdir(parents=True,exist_ok=False)
dump(out/'full_view_readiness.json',dict(status='READY_FIXED_PRIMARY_FULL_VIEW',source_path=p['primary_path'],source_SHA256=p['primary_SHA256'],geometry_cases=2,synthetic_repetition_pixels_checked=96,source_pixels_not_decoded_by_preparation=True,manual_views_so_far=0,view_budget_remaining=5))
