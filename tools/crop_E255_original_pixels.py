from pathlib import Path
import sys,re
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
page,name,*coords=sys.argv[1:];assert page in ('f106r','f106v','f78v') and re.fullmatch('[A-Za-z0-9_]+',name);box=tuple(map(int,coords));assert len(box)==4
O=Path('results/E255/v1');c=next(r for r in load(O/'selection.json') if r['page']==page);m=c['image_metadata'];assert sha(m['local_path'])==m['sha256'];im=Image.open(m['local_path']);assert list(im.size)==m['dimensions'] and 0<=box[0]<box[2]<=im.width and 0<=box[1]<box[3]<=im.height;path=O/'crop_manifest.json';old=load(path) if path.exists() else [];assert sum(r['page']==page for r in old)<3;p=Path('data/images/E255')/(page+'_'+name+'.png');assert not p.exists();im.crop(box).save(p);old.append(dict(page=page,name=name,source=m['local_path'],source_sha256=m['sha256'],box_xyxy=list(box),path=p.as_posix(),sha256=sha(p),exact_original_pixel_rectangle=True,manual_source_guided_localization=True));dump(path,old);print(dict(status='crop_saved',path=p.as_posix(),box=list(box)))
