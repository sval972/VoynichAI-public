"""Save an exact rectangle and immutable provenance; at most three per case."""
import argparse,hashlib,json
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('slot',choices=['Y0Q0','Y0Q1','Y1Q0','Y1Q1']);ap.add_argument('box',nargs=4,type=int);a=ap.parse_args()
    reg=json.loads((ROOT/'data/metadata/E1113_preregistration.json').read_text());assert sha('tools/crop_E1113.py')==reg['bindings']['tools/crop_E1113.py']
    old=list((ROOT/'results/E1113/v1').glob('crop_'+a.slot+'_*.json'));assert len(old)<3
    index=len(old)+1;acq=json.loads((ROOT/'results/E1113/v1/acquisition_retry.json').read_text());assert acq['status']=='acquired'
    assert sha(acq['path'])==acq['sha256']
    path=f'data/images/E1113/{a.slot}_{index}.png';assert not (ROOT/path).exists()
    with Image.open(ROOT/acq['path']) as im:
        x0,y0,x1,y1=a.box;assert 0<=x0<x1<=im.width and 0<=y0<y1<=im.height
        im.crop(a.box).save(ROOT/path)
    record=dict(slot=a.slot,attempt=index,box=a.box,source=acq['path'],source_sha256=acq['sha256'],
        path=path,sha256=sha(path),derivation='Exact original-pixel rectangle; no resampling or enhancement')
    with (ROOT/f'results/E1113/v1/crop_{a.slot}_{index}.json').open('x',encoding='utf-8') as f:json.dump(record,f,indent=2);f.write('\n')
    print(path)
if __name__=='__main__':main()

