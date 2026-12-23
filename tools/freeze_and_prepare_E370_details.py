from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/E370_preregistration.json');r=load('results/E370/acquisition_receipt.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
assert r['success'] and r['status']==200 and sha(r['path'])==r['sha256']
p=Path('data/metadata/E370_detail_regions_freeze.json');assert not p.exists()
regions=[dict(target='f76r.4',box=[180,360,850,620]),dict(target='f76r.14',box=[180,800,1050,1000]),dict(target='f76r.37',box=[180,1715,1450,1900])]
whole=dict(whole_views=1,original_requested_detail='original',source_size=[2793,3769],tool_reported_rendered_size=[2750,3711],observation='Page primarily occupied by prose text blocks with detached short marks in the left margin. Supplied source contexts plausibly identify the three target marks in upper block: first around fourth physical line, second around a middle line, third beside final short line. No clear paragraph-start association adopted; source S3 FAIL retained. Other marginal marks visible but not transcribed/classified.',locations_provisional_until_detail=True,no_unrelated_word_or_mark_transcription=True,no_semantic_or_phonetic_assignment=True)
dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={'data/metadata/E370_preregistration.json':sha('data/metadata/E370_preregistration.json'),r['path']:r['sha256']},whole_view_observation=whole,regions=regions,all_crops_frozen_simultaneously_before_any_detail_view=True,all_regions_approximate=True,no_replacement_or_iterative_crop=True))
R=Path('results/E370/inspection');assert not R.exists();R.mkdir();receipts=[]
with Image.open(r['path']) as im:
    assert list(im.size)==[2793,3769]
    for region in regions:
        box=region['box'];crop=im.crop(box).convert('RGB');out=R/(region['target'].replace('.','_')+'_context.png');crop.save(out)
        receipts.append(dict(target=region['target'],source=r['path'],source_sha256=r['sha256'],box=box,crop=out.as_posix(),crop_sha256=sha(out),actual_crop_size=[box[2]-box[0],box[3]-box[1]],no_resize_rotation_enhancement=True))
dump(R/'crop_receipts.json',receipts);print(dict(status='frozen_and_prepared',detail_regions=len(receipts)))
