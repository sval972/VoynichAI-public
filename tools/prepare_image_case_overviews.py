from pathlib import Path
from PIL import Image
from tools.run_positional_inventory import ROOT,load,dump,sha
entries=[]
for e in load('results/E033/v1/acquisition.json')['images']:
 if e['status']!='acquired':continue
 p=ROOT/'data/images/E033/previews'/(e['page']+'_display800.jpg')
 assert not p.exists()
 with Image.open(ROOT/e['path']) as im:
  size=(800,round(im.height*800/im.width));im.resize(size,Image.Resampling.LANCZOS).save(p,quality=55)
 entries.append(dict(page=e['page'],source=e['path'],source_sha256=e['sha256'],path=p.relative_to(ROOT).as_posix(),sha256=sha(p),dimensions=list(size),derivation='Whole-page overview resized with LANCZOS to width800 and JPEG55 for display only. The larger width1000 previews exceeded tool text transport limits; no pixels were interpreted from failed transmissions. Original pixels retained for crops.'))
dump(ROOT/'results/E033/v1/display_overviews.json',entries)
print([(e['page'],(ROOT/e['path']).stat().st_size) for e in entries])
