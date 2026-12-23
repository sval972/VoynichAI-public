"""Append bounded exact-source rectangles and JPEG display aids for E045."""
import sys,math
from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump
locus=sys.argv[1];box=list(map(float,sys.argv[2:6]));reason=sys.argv[6];selection=load('results/E045/v1/selection.json');case=next(c for c in selection['cases'] if c['event'] and c['event']['locus_id']==locus);page=case['event']['page'];acq=next(e for e in load('results/E045/v1/acquisition.json')['images'] if e['page']==page and e['status']=='acquired');env=acq['viewing_envelope'];sx=(env[2]-env[0])/acq['overview_size'][0];sy=(env[3]-env[1])/acq['overview_size'][1];rect=[math.floor(env[0]+box[0]*sx),math.floor(env[1]+box[1]*sy),math.ceil(env[0]+box[2]*sx),math.ceil(env[1]+box[3]*sy)];assert env[0]<=rect[0]<rect[2]<=env[2] and env[1]<=rect[1]<rect[3]<=env[3];rp=ROOT/'results/E045/v1/regions.json';regions=load(rp) if rp.exists() else [];n=sum(r['locus_id']==locus for r in regions);assert n<3;assert sha(acq['path'])==acq['sha256'];stem=locus.replace('.','_')+'_'+str(n+1);p=ROOT/'data/images/E045'/ (stem+'.png');j=p.with_suffix('.jpg');assert not p.exists() and not j.exists()
with Image.open(ROOT/acq['path']) as im:
 crop=im.crop(rect);crop.save(p);crop.save(j,quality=85);size=list(crop.size)
regions.append(dict(created_utc=datetime.now(timezone.utc).isoformat(),locus_id=locus,page=page,source=acq['path'],source_sha256=acq['sha256'],overview_request=box,rectangle=rect,reason=reason,path=p.relative_to(ROOT).as_posix(),sha256=sha(p),display=j.relative_to(ROOT).as_posix(),display_sha256=sha(j),dimensions=size,derivation='PNG exact crop of decoded original JPEG; same-size JPEG85 display aid, no resizing/sharpening'));dump(rp,regions);print(regions[-1])
