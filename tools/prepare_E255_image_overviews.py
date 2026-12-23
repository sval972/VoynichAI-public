from pathlib import Path
import sys
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E255/v1');freeze=load('data/metadata/E255_case_freeze.json');assert sha(freeze['selection'])==freeze['selection_sha256'];D=Path('data/images/E255');assert not D.exists();D.mkdir();rows=[]
for c in load(freeze['selection']):
    m=c['image_metadata'];assert sha(m['local_path'])==m['sha256'];im=Image.open(m['local_path']);assert list(im.size)==m['dimensions'];p=D/(c['page']+'_overview.png');im.resize((1000,round(im.height*1000/im.width)),Image.Resampling.LANCZOS).save(p);rows.append(dict(page=c['page'],source=m['local_path'],source_sha256=m['sha256'],path=p.as_posix(),sha256=sha(p),dimensions=[1000,round(im.height*1000/im.width)],presentation_only=True,source_pixels_not_changed=True))
dump(O/'overviews.json',rows);print(dict(status='overviews_prepared',pages=len(rows)))
