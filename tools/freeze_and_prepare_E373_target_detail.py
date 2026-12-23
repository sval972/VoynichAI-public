from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
reg=load('data/metadata/E373_preregistration.json');verify_bindings(reg['bindings']);panel=load('data/metadata/E373_panel_region_freeze.json');verify_bindings(panel['bindings'])
p=Path('data/metadata/E373_target_region_freeze.json');assert not p.exists()
box=[6270,1320,7150,2090]
obs=dict(panel_views=1,panel_requested_detail='original',panel_actual_size=[2660,2640],panel_tool_resize_notice=None,source_guided_candidate='Lower-left sector of rightmost diagram near supplied07:00; several oblique text groups, human figures and stars occur here. Exact two-token correspondence remains provisional until fixed detail.',exclusive_object_binding_already_unresolved=True,no_other_label_transcription=True,source_clock_not_precise_coordinate=True)
dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={'data/metadata/E373_preregistration.json':sha('data/metadata/E373_preregistration.json'),'data/metadata/E373_panel_region_freeze.json':sha('data/metadata/E373_panel_region_freeze.json'),reg['source_image']:sha(reg['source_image'])},panel_view_observation=obs,crop_box=box,approximate_geometry=True,target_detail_views_authorized=1,no_replacement_or_iterative_crop=True))
R=Path('results/E373/inspection');out=R/'fixed_source_guided_target_context.png';assert not out.exists()
with Image.open(reg['source_image']) as im:im.crop(box).convert('RGB').save(out)
dump(R/'target_crop_receipt.json',dict(source=reg['source_image'],source_sha256=sha(reg['source_image']),crop_box=box,crop=out.as_posix(),crop_sha256=sha(out),actual_size=[880,770],no_resize_rotation_enhancement=True))
print('E373 final source-guided detail prepared; no replacement view budget remains')
