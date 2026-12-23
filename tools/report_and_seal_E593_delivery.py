from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for p in ['data/metadata/E593_preregistration.json','data/metadata/E593_output_freeze.json']:bindings.update(load(p)['bindings'])
verify_bindings(bindings)
for t in ['E593_FIXED_IMAGE_SERVICE_METADATA','E593_DELIVERED_FRAME_PREPARATION','E593_INDEPENDENT_DELIVERY_PREVIEW_AUDIT']:check_guard(t)
a=load('results/E593/v1/independent_delivery_audit.json');v=load('data/metadata/E593_manual_view_input_freeze.json');assert a['admitted']==2 and len(v['views'])==4
for r in v['views']:assert sha(r['path'])==r['sha256']
target=Path('data/metadata/E593_manual_view_outcome.json');assert not target.exists();dump(target,dict(recorded_utc=datetime.now(timezone.utc).isoformat(),views_consumed=4,budget_exhausted=True,outcomes=[dict(source=0,status='PARTIALLY_USABLE_DAMAGED_HANDWRITING'),dict(source=1,status='NOT_READY_ORNAMENT_NO_MAIN_TEXT_IN_FIXED_VIEWS')],P3=False,no_native_pixels=True,observations_path='research/notes/E593_FIXED_FOUR_VIEW_OBSERVATIONS.md'))
dump(Path('results/E593/retention_validation.json'),dict(status='pass_delivery_and_preserved_partial_readiness',P1=True,P2=True,P3=False,service_GETs=2,new_image_GETs=0,views=4,no_native_pixels=True))
extras=['src/imaging/delivered_frame_geometry.py','tests/test_delivered_frame_geometry.py','research/notes/E593_FIXED_FOUR_VIEW_OBSERVATIONS.md','literature/raw/E593_IIIF_primary_documentation.json']+[p.as_posix() for p in Path('literature/raw/E593').iterdir() if p.is_file()]
print(seal('E593','reports/E593_DELIVERED_HISTORICAL_RENDERING_REPORT.md','E593 service metadata confirms 4000px caps and fixed delivered previews; four views exhausted. One damaged handwriting sample partially usable, second candidate ornament/NOT READY. H012 native comparison untested.',extras,'Outcome-informed delivered-plane source readiness; no native shape or language evidence',bindings))
