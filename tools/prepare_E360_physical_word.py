from pathlib import Path
import sys
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/E360_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
R=Path('results/E360/inspection');assert not R.exists();R.mkdir(parents=True);records=[]
for r in reg['regions']:
    with Image.open(r['source']) as image:
        full_size=list(image.size)
        with image.crop(r['box']).convert('RGB') as crop:
            assert list(crop.size)==r['size'];out=R/(r['id']+'.png');crop.save(out)
    records.append(dict(region=r,full_source_size=full_size,source_sha256=sha(r['source']),crop=out.as_posix(),crop_sha256=sha(out),actual_crop_size=r['size']))
dump(R/'crop_receipts.json',records);print(dict(crops=len(records),total_view_budget=2))
