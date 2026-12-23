import argparse,sys
from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump
from src.corpus.foldout_mapping import validate_box
ap=argparse.ArgumentParser();ap.add_argument('name');ap.add_argument('slot');ap.add_argument('box',type=int,nargs=4);a=ap.parse_args();m=next(x for x in load('results/E034/v1/mapping.json')['mappings'] if x['slot']==a.slot);validate_box(a.box,m['viewing_envelope']);assert (ROOT/'results/E034/v1/panel_localization.json').exists()
acq=next(e for e in load('results/E034/v1/acquisition.json')['images'] if e['slot']==a.slot);assert sha(acq['path'])==acq['sha256'];p=ROOT/'data/images/E034'/(a.name+'.png');assert not p.exists();manifest=ROOT/'results/E034/v1/regions.json';rows=load(manifest) if manifest.exists() else [];assert sum(x['slot']==a.slot for x in rows)<4
with Image.open(ROOT/acq['path']) as im:im.crop(a.box).save(p)
rows.append(dict(name=a.name,slot=a.slot,source=acq['path'],source_sha256=acq['sha256'],box=a.box,path=p.relative_to(ROOT).as_posix(),sha256=sha(p),created_utc=datetime.now(timezone.utc).isoformat(),derivation='Exact source-pixel rectangle inside frozen viewing envelope; no enhancement.'))
dump(manifest,rows)
