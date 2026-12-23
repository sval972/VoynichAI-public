"""Single navigation and ten original-pixel windows, after SHA-history review."""
import sys,json
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1146_io import load,reg,verify,sha,save

def main():
    x=reg();verify(load('data/metadata/E1146_code_freeze.json'));source=load('results/E1146/source_received.json');assert sha(source['path'])==source['sha256'];assert load('results/E1146/source_history_review.json')['physical_access_ready'] is True
    folder=R/'results/E1146/physical';folder.mkdir(exist_ok=True)
    with Image.open(R/source['path']) as im:
        im=im.convert('RGB')
        if sys.argv[1]=='navigation':
            assert not (folder/'navigation.png').exists();height=round(im.height*1000/im.width);dest=folder/'navigation.png';im.resize((1000,height),Image.Resampling.LANCZOS).save(dest);save('results/E1146/physical/navigation_receipt.json',dict(source_sha256=source['sha256'],path=dest.relative_to(R).as_posix(),size=[1000,height],method='LANCZOS navigation ONLY',view_budget_consumed=1))
        elif sys.argv[1]=='crop':
            selection=load('results/E1146/physical/selection.json');assert selection['source_sha256']==source['sha256'] and selection['selected_before_interval_measurement'] is True;row=sys.argv[2];kind=sys.argv[3];assert row in ('P1','P2','P3','P4','P5') and kind in ('context','detail');old=list(folder.glob('crop_*_receipt.json'));assert len(old)<10 and not any(load(p.relative_to(R).as_posix())['row']==row and load(p.relative_to(R).as_posix())['kind']==kind for p in old);box=list(map(int,sys.argv[4:8]));assert len(box)==4 and 0<=box[0]<box[2]<=im.width and 0<=box[1]<box[3]<=im.height;i=len(old)+1;dest=folder/f'crop_{i:02d}_{row}_{kind}.png';crop=im.crop(tuple(box));crop.save(dest);save(f'results/E1146/physical/crop_{i:02d}_receipt.json',dict(row=row,kind=kind,box=box,source_sha256=source['sha256'],path=dest.relative_to(R).as_posix(),sha256=sha(dest.relative_to(R)),size=list(crop.size),view_budget_consumed=1))
        else:raise ValueError('Frozen mode')
    assert sum(p.stat().st_size for p in folder.rglob('*') if p.is_file())<=x['derived_cap'];print('E1146pixelartifact saved, no extra source/frame',flush=True)
if __name__=='__main__':main()
