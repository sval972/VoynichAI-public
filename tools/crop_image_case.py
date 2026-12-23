"""Create an exact source-pixel crop; append provenance, never overwrite."""
import argparse,sys
from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump
ap=argparse.ArgumentParser();ap.add_argument('name');ap.add_argument('page');ap.add_argument('box',nargs=4,type=int);a=ap.parse_args()
acq=load('results/E033/v1/acquisition.json');e=next(e for e in acq['images'] if e['page']==a.page and e['status']=='acquired');assert sha(e['path'])==e['sha256']
folder=ROOT/'data/images/E033/regions';folder.mkdir(exist_ok=True);p=folder/(a.name+'.png');assert not p.exists()
with Image.open(ROOT/e['path']) as im:
 x0,y0,x1,y1=a.box;assert 0<=x0<x1<=im.width and 0<=y0<y1<=im.height
 im.crop(a.box).save(p)
manifest=ROOT/'results/E033/v1/regions.json';rr=load(manifest) if manifest.exists() else []
rr.append(dict(name=a.name,page=a.page,source=e['path'],source_sha256=e['sha256'],box_xyxy_original_pixels=a.box,path=p.relative_to(ROOT).as_posix(),sha256=sha(p),created_utc=datetime.now(timezone.utc).isoformat(),derivation='Exact original-pixel rectangle; no resizing, enhancement or reconstruction. Localization judgment recorded separately.'))
dump(manifest,rr);print(p.name,(x1-x0,y1-y0))
