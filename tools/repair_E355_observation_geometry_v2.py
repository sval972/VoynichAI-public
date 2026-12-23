from pathlib import Path
import sys
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
old='data/metadata/E355_reference_observations_v1.json';o=load(old)
assert o['source_actual_size']==[2383,3999] and not Path('data/metadata/E355_reference_observation_freeze.json').exists()
with Image.open(o['source']) as im:assert list(im.size)==[2383,3642]
o['source_actual_size']=[2383,3642];o['target_approximate_raw_box']=[285,1430,1950,1680]
o['supersedes_unfrozen_geometry_only']=dict(path=old,sha256=sha(old),failure='pre-freeze header assertion: actual [2383,3642] versus mistakenly recorded [2383,3999]',no_new_image_view=True,word_observations_unchanged=True,bounding_box_coarse_not_pixel_verified=True)
out=Path('data/metadata/E355_reference_observations_v2.json');assert not out.exists();dump(out,o)
dump(Path('logs/E355_unfrozen_geometry_preflight_failure.json'),dict(failed_script='tools/freeze_E355_reference_observations.py',exit_code=1,error='AssertionError: ([2383, 3642], [2383, 3999])',before_registration_commit_or_grading=True,old_v1_preserved=True,physical_storage_failure=False,correction_path=out.as_posix()))
print('E355 v1 retained; header geometry corrected in v2 before freeze, no additional view')
