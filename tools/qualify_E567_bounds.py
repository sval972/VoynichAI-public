from pathlib import Path
from datetime import datetime,timezone
import sys,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.mapped_context_view import enclosing_box
p=load('data/metadata/E567_preregistration.json');verify_bindings(p['bindings']);s=unittest.defaultTestLoader.discover('tests',pattern='test_mapped_context_view.py');r=unittest.TextTestRunner(verbosity=2).run(s);assert r.wasSuccessful() and r.testsRun==10;maps={key:enclosing_box(p['source_'+key+'_box'],p['annotation_to_optical_candidate_matrix'],*p['raw_dimensions']) for key in ['core','context']};target=Path('data/metadata/E567_mapped_bound_freeze.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_native_optical_crop_preparation=True,fixtures=10,bindings={'data/metadata/E567_preregistration.json':sha('data/metadata/E567_preregistration.json')},mapped_boxes=maps));print(dict(status='qualified_bounds_frozen',bounds={k:v['containing_pixel_box'] for k,v in maps.items()}))
