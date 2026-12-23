"""Independent frame/source and pixel audit; does not certify visual judgments."""
import gzip,hashlib,json
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def main():
    destination=ROOT/'results/E1113/v1/audit.json';assert not destination.exists()
    for p,h in load('data/metadata/E1113_preregistration.json')['bindings'].items():assert sha(p)==h,p
    assert sha('results/E1113/v1/selection.json')==load('data/metadata/E1113_selection_freeze.json')['selection_sha256']
    selection=load('results/E1113/v1/selection.json');frame=[];sources={}
    for i,line in enumerate(gzip.open(ROOT/'results/E030/v1/records.jsonl.gz','rt',encoding='utf-8')):
        r=json.loads(line);assert r['split']=='train'
        if r['page']!='f108r':continue
        assert r['folio_group']=='f108' and load('data/metadata/folio_split.json')['f108']['split']=='train'
        sources[r['view'],r['locus_id']]=dict(source_index=i,record=r)
        if r['view']!='ZL|strict-v1':continue
        for j,w in enumerate(r['tokens']):
            if j<2 or j==len(r['tokens'])-1:continue
            if w not in ('okedy','qokedy'):continue
            text=f"E1113-v1|{r['locus_id']}|{j}"
            frame.append(dict(source_index=i,locus=r['locus_id'],index=j,page='f108r',group='f108',
                base=list('okedy'),role='INTERIOR',q=w.startswith('q'),y=r['tokens'][j-1].endswith('y'),
                excluded=False,rank=hashlib.sha256(text.encode()).hexdigest()))
    frame.sort(key=lambda r:(r['rank'],r['locus'],r['index']));assert frame==selection['frame']
    for c in selection['cases']:
        expected=next((r for r in frame if (r['y'],r['q'])==(c['previous_y'],c['target_q'])),None)
        assert c['event']==expected
        for w in ('ZL','IT'):assert c['sources'][w]==sources.get((w+'|strict-v1',expected['locus']))
    assert load('results/E1113/v1/request_1.json')['success'] is False
    assert load('results/E1113/v1/request_2.json')['success'] is True
    assert load('results/E1113/v1/acquisition.json')['status']=='failed'
    acq=load('results/E1113/v1/acquisition_retry.json');assert sha(acq['path'])==acq['sha256']
    assert acq['remaining_requests']==0 and acq['bytes']==(ROOT/acq['path']).stat().st_size
    assert sha(acq['preview'])==acq['preview_sha256']
    crops=list((ROOT/'results/E1113/v1').glob('crop_*.json'));pixels=0
    with Image.open(ROOT/acq['path']) as original:
        assert list(original.size)==[2641,3787]
        with Image.open(ROOT/acq['preview']) as preview:assert list(preview.size)==acq['preview_size']
        for p in crops:
            c=json.loads(p.read_text());assert c['source_sha256']==acq['sha256'] and sha(c['path'])==c['sha256']
            x0,y0,x1,y1=c['box'];assert 0<=x0<x1<=original.width and 0<=y0<y1<=original.height
            with Image.open(ROOT/c['path']) as saved:
                expected=original.crop(c['box']);assert saved.mode==expected.mode and saved.size==expected.size
                assert saved.tobytes()==expected.tobytes();pixels+=saved.width*saved.height
    review=load('results/E1113/v1/visual_review.json')
    assert {c['slot'] for c in review['cases']}=={c['slot'] for c in selection['cases']}
    for c in review['cases']:
        s=next(s for s in selection['cases'] if s['slot']==c['slot'])
        assert c['locus']==s['event']['locus'] and c['index']==s['event']['index']
        assert len([p for p in crops if c['slot'] in p.name])==3
        assert c['extra_initial_mark'] in ('present','absent','unclear') and c['preceding_gap'] in ('visible','absent','unclear')
        for evidence in c['evidence']:assert (ROOT/'data/images/E1113'/evidence).exists()
    assert review['outcome']=='UNASSESSABLE_PANEL' and len(review['unclear_cases'])==1
    out=dict(passed=True,frame_occurrences=len(frame),selected_cases=4,exact_crops=len(crops),
        source_pixels_compared=pixels,original_failed_request_preserved=True,
        sourceguided_visual_judgments_not_independently_verified=True,
        no_protected_text_read=True,no_production_selection_imports=True)
    destination.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out))
if __name__=='__main__':main()
