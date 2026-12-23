from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from PIL import Image
p=load('data/metadata/E436_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E436_acquired_source_binding_v1.json')['bindings']);o=Path('results/E436/v1');plan=load(o/'derived_crop_plan.json');assert plan['all_views_permitted'];path=o/'fixed_region1_context.png';assert not path.exists();box=plan['plan']['clipped_integer_box'];frame=load(o/'source_frame.json')
with Image.open(frame['image_path']) as im:im.load();crop=im.crop(box);crop.save(path)
dump(o/'crop_pixel_binding.json',dict(path=path.as_posix(),sha256=sha(path),raw_image_sha256=sha(frame['image_path']),frozen_box=box,size=list(crop.size),mode=crop.mode,no_rotation_resize_mask_filter_or_overlay=True));print('Fixed region1 crop prepared from pre-view frozen geometry')
