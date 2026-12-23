"""Exact panel, receipt and pixel audit; not independent visual paleography."""
import sys,json,gzip,hashlib
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1130_physical_io import check,load,write,sha
def main():
    reg=check();base=R/'results/E1130/physical';panel=load('results/E1130/physical/panel.json')
    old=json.load(gzip.open(R/'results/E1130/selection/selection.json.gz','rt'));page=next(p for p in old['pages'] if p['page']==old['history_candidates'][0]);assert panel['pairs']==page['selected_pairs'] and panel['image']==page['image']
    acq=load('results/E1130/physical/acquisition.json');assert acq['url']==panel['image']['url']==acq['resolved_url'] and acq['success'] and sha(acq['path'])==acq['sha256']
    requests=list(base.glob('request_[12].json'));assert 1<=len(requests)<=2
    for p in requests:
        r=json.loads(p.read_text());assert r['url']==acq['url']
        if 'path' in r:assert sha(r['path'])==r['sha256'] and (R/r['path']).stat().st_size==r['bytes']<=30000001
    assert sha(acq['preview'])==acq['preview_sha256'];crops=list(base.glob('crop_*.json'));assert len(crops)<=16;counts={};pixels=0
    with Image.open(R/acq['path']) as im:
        assert im.size==(2793,3761)
        for p in crops:
            c=json.loads(p.read_text());slot=c['slot'];counts[slot]=counts.get(slot,0)+1;assert counts[slot]<=2
            assert slot in [f'P{i}{s}' for i in range(1,5) for s in 'ab'] and sha(c['path'])==c['sha256'] and c['source_sha256']==acq['sha256']
            x,y,z,t=c['box'];assert 0<=x<z<=2793 and 0<=y<t<=3761 and t-y<=220
            with Image.open(R/c['path']) as crop:
                expected=im.crop((x,y,z,t));assert crop.mode==expected.mode and crop.size==expected.size and crop.tobytes()==expected.tobytes();pixels+=crop.width*crop.height
    review=load('results/E1130/physical/visual_review.json');assert [p['pair'] for p in review['pairs']]==[1,2,3,4]
    for p in review['pairs']:
        assert len(p['secure_endpoints'])==2 and p['judgment'] in (('COMPARABLE','INCOMPATIBLE','UNCLEAR') if p['pair'] in (1,3) else ('DISTINCT','COLLAPSED','UNCLEAR'))
        assert all(p['secure_endpoints']) or p['judgment']=='UNCLEAR'
    expected='TARGETED_MISMATCH_PRESENT' if any(p['judgment'] in ('INCOMPATIBLE','COLLAPSED') for p in review['pairs']) else ('LIMITED_GRAPHIC_CORRESPONDENCE' if all(p['judgment'] in ('COMPARABLE','DISTINCT') for p in review['pairs']) else 'UNASSESSABLE_PANEL')
    assert review['outcome']==expected and review['independent_paleography'] is False
    write('results/E1130/physical/audit.json',dict(audit='PASS',exact_original_pixel_crops=len(crops),pixels=pixels,requests=len(requests),sourceguided_visual_judgments_not_independently_verified=True,outcome=expected))
    print('PASS',expected,len(crops),pixels)
if __name__=='__main__':main()
