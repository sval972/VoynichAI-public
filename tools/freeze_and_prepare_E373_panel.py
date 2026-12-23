from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
reg=load('data/metadata/E373_preregistration.json');verify_bindings(reg['bindings'])
p=Path('data/metadata/E373_panel_region_freeze.json');assert not p.exists()
box=[6000,150,8660,2790]
obs=dict(whole_views=1,requested_detail='original',source_size=[8865,3018],tool_reported_rendered_size=[5450,1856],whole_layout='Four circular diagrams arranged horizontally. Bound gutter after leftmost diagram, followed by three recto panels/folds; rightmost diagram belongs to third recto panel by the documented orientation rule. Exact target lettering not yet certified at this scale.',panel_assignment_supported_with_fold_orientation=True,approximate_binding_gutter_raw_x=2320,rightmost_recto_panel_candidate=True,source_clock_is_guidance_not_coordinate=True,no_central_object_name=True,no_unrelated_label_transcription=True)
dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={'data/metadata/E373_preregistration.json':sha('data/metadata/E373_preregistration.json'),reg['source_image']:sha(reg['source_image'])},whole_view_observation=obs,crop_box=box,approximate_geometry=True,panel_views_authorized=1,no_replacement_or_iterative_crop=True))
R=Path('results/E373/inspection');assert not R.exists();R.mkdir(parents=True)
with Image.open(reg['source_image']) as im:
    assert list(im.size)==reg['source_size'];out=R/'fixed_f72r3_panel.png';im.crop(box).convert('RGB').save(out)
dump(R/'panel_crop_receipt.json',dict(source=reg['source_image'],source_sha256=sha(reg['source_image']),crop_box=box,crop=out.as_posix(),crop_sha256=sha(out),actual_size=[2660,2640],no_resize_rotation_enhancement=True))
print('E373 fixed rightmost documented TRAIN panel prepared before its single view')
