from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
reg=load('data/metadata/E380_preregistration.json');verify_bindings(reg['bindings']);check_guard('E380_known_botanical_acquisition_v1')
r=load('results/E380/acquisition_receipt.json');assert r['success'] and r['actual_size']==[398,600] and sha(r['path'])==r['sha256']
p=Path('data/metadata/E380_detail_region_freeze.json');assert not p.exists()
boxes=[dict(entry=1,name='supplied_first_inscription',box=[28,222,188,262]),dict(entry=2,name='supplied_second_inscription',box=[160,477,278,511])]
whole=dict(whole_views=1,requested_detail='original',tool_rendered_size=[398,600],source_size=[398,600],layout='One ruled rectangular illustration frame. Large upright narrow-leafed plant at left; curved stream and human figure/net at right; additional branches at lower right. First supplied label lies in two separated segments near lower leaves; second near bottom frame. Tiny additional marks and image credit are retained but not transcribed.',both_supplied_candidate_regions_localized=True,complete_first_supplied_ink_reading_not_yet_supported=True,source_is_small_advertised_derivative=True,no_modern_taxon_identification=True,no_native_comparison=True)
dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={'data/metadata/E380_preregistration.json':sha('data/metadata/E380_preregistration.json'),r['path']:r['sha256']},whole_view_observation=whole,details=boxes,all_bounds_frozen_together_before_generation_or_detail_views=True,no_replacements=True))
R=Path('results/E380/inspection');assert not R.exists();R.mkdir()
receipts=[]
with Image.open(r['path']) as im:
    for d in boxes:
        out=R/(d['name']+'.png');im.crop(d['box']).convert('RGB').save(out)
        receipts.append(dict(**d,path=out.as_posix(),sha256=sha(out),size=[d['box'][2]-d['box'][0],d['box'][3]-d['box'][1]],no_resize_rotation_or_enhancement=True))
dump(R/'crop_receipts.json',receipts);print('E380 both original-pixel label crops frozen/prepared before single views')
