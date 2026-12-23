from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/E367_preregistration.json');r=load('results/E367/acquisition_receipt.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
assert r['success'] and r['status']==200 and sha(r['path'])==r['sha256']
p=Path('data/metadata/E367_detail_region_freeze.json');assert not p.exists()
box=[1070,1195,2210,1390]
obs=dict(whole_views=1,original_requested_detail='original',source_size=[2882,3769],tool_reported_rendered_size=[2783,3640],whole_view_observation='Two prose text blocks above illustrations; supplied seven-token locus plausibly aligns to final short line of second block. Candidate target near its right half, no name or botanical identification.',location_provisional_until_detail=True,approximate_original_coordinate_crop=box,no_unrelated_word_transcription=True,no_new_f71_view=True)
dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={'data/metadata/E367_preregistration.json':sha('data/metadata/E367_preregistration.json'),r['path']:r['sha256']},whole_view_observation=obs,crop_box=box,crop_is_approximate=True,detail_views_authorized=1,no_replacement_or_iterative_crop=True))
R=Path('results/E367/inspection');assert not R.exists();R.mkdir()
with Image.open(r['path']) as im:
    assert list(im.size)==[2882,3769]
    crop=im.crop(box).convert('RGB');out=R/'fixed_supplied_prose_line.png';crop.save(out)
dump(R/'crop_receipt.json',dict(source=r['path'],source_sha256=r['sha256'],crop_box=box,actual_crop_size=[1140,195],crop=out.as_posix(),crop_sha256=sha(out),no_resize_rotation_enhancement=True))
print(dict(status='frozen_and_prepared',crop=out.as_posix(),size=[1140,195]))
