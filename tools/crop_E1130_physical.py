"""At most two exact-source rectangles per frozen endpoint; preserve all attempts."""
import sys,argparse
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1130_physical_io import check,load,write,sha
from src.statistics.physical_form_review import checked_box,SLOTS
def main():
    a=argparse.ArgumentParser();a.add_argument('slot',choices=SLOTS);a.add_argument('box',nargs=4,type=int);v=a.parse_args();reg=check();base=R/'results/E1130/physical'
    assert not (base/'visual_review.json').exists(),'Reading closed'
    old=list(base.glob('crop_'+v.slot+'_*.json'));assert len(old)<reg['crops_per_slot'];n=len(old)+1
    acq=load('results/E1130/physical/acquisition.json');assert acq['success'] and sha(acq['path'])==acq['sha256']
    p=f'data/images/E1130/{v.slot}_{n}.png';assert not (R/p).exists()
    with Image.open(R/acq['path']) as im:
        box=checked_box(v.box,im.size);im.crop(box).save(R/p)
    write(f'results/E1130/physical/crop_{v.slot}_{n}.json',dict(slot=v.slot,attempt=n,box=list(box),path=p,sha256=sha(p),source_path=acq['path'],source_sha256=acq['sha256'],derivation='Unaltered decoded original pixels; no resize/enhancement'))
    assert sum(p.stat().st_size for p in (R/'data/images/E1130').iterdir())<reg['artifact_cap_bytes']
    print(p,flush=True)
if __name__=='__main__':main()
