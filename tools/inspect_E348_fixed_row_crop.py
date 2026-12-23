from pathlib import Path
import math,sys
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
reg=load('data/metadata/E348_preregistration.json')
for p,h in reg['bindings'].items(): assert sha(p)==h,p
source='literature/raw/LR034/bsb00013084_original1v.jpg'; out=Path('results/E348/inspection'); out.mkdir(parents=True,exist_ok=True)
target=out/'fixed_first_row_region.png'; assert not target.exists()
with Image.open(source) as image:
    w,h=image.size; x0,y0,x1,y1=reg['crop_normalized']; box=(math.floor(w*x0),math.floor(h*y0),math.ceil(w*x1),math.ceil(h*y1))
    image.crop(box).save(target)
dump(out/'crop_receipt.json',dict(source=source,source_sha256=sha(source),source_size=[w,h],box=list(box),normalized=reg['crop_normalized'],target=target.as_posix(),target_sha256=sha(target),fixed_before_crop_and_no_replacement=True,raw_preserved=True,not_independent_or_blind_annotation=True))
print(dict(box=box,target=target.as_posix()))
