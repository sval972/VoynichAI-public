"""Independent interval arithmetic, source identity and lossless ROI accounting."""
import sys,math
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1146_io import load,save,reg,verify,sha

def independent(panel):
    if not panel.get('eligible_paragraph'):return dict(outcome='UNASSESSABLE_PANEL',reason='paragraph/source eligibility not established',transitions=[])
    rows=panel['rows'];assert [r['id'] for r in rows]==[f'P{i}' for i in range(1,6)]
    if any(not r.get('endpoint_secure') or r.get('left') is None or r.get('right') is None for r in rows):return dict(outcome='UNASSESSABLE_PANEL',reason='all five span bounds required',transitions=[])
    for r in rows:
        for k in ('left','right'):assert len(r[k])==2 and all(type(v)==int and v>=0 for v in r[k]) and r[k][1]-r[k][0]>=6
        assert r['left'][1]<r['right'][0]
    lower=max(r['right'][0] for r in rows);span=max(r['right'][1] for r in rows)-min(r['left'][0] for r in rows);gap=math.ceil(span/20);spare=math.ceil(span/100);ts=[]
    for i in range(4):
        a,b=rows[i:i+2];z=dict(from_row=a['id'],to_row=b['id'])
        if not a.get('paragraph_secure') or not b.get('paragraph_secure') or not b.get('first_word_secure') or b.get('first_word_width') is None:z.update(status='UNRESOLVED',reason='paragraph/wholeword ambiguity retained')
        else:
            w=b['first_word_width'];assert all(type(v)==int and v>=0 for v in w) and w[1]-w[0]>=6;limit=lower-spare;edge=a['right'][1]+gap+w[1];z.update(status='CLEAR_FIT' if edge<=limit else 'NOT_CLEAR_FIT',worst_right_plus_gap_word=edge,conservative_margin_threshold=limit,clearance=lower-edge,spare_required=spare)
        ts.append(z)
    clear=sum(z['status']=='CLEAR_FIT' for z in ts);unknown=sum(z['status']=='UNRESOLVED' for z in ts);outcome='COMMON_MARGIN_GREEDY_WRAP_CONTRADICTED' if clear>=2 else ('UNASSESSABLE_PANEL' if unknown else 'NOT_CONTRADICTED_BY_THIS_PANEL');return dict(outcome=outcome,R_lower=lower,span_upper=span,gap_allowance=gap,spare_margin=spare,clear_fits=clear,unresolved=unknown,transitions=ts)

def main():
    x=reg();verify(load('data/metadata/E1146_code_freeze.json'));s=load('results/E1146/source_received.json');assert sha(s['path'])==s['sha256'] and s['page']=='f103r' and s['split']=='TRAIN';assert load('results/E1146/source_history_review.json')['physical_access_ready'] is True;requests=list((R/'results/E1146/requests').glob('attempt*_result.json'));assert 1<=len(requests)<=2 and sum(load(p.relative_to(R).as_posix())['success'] for p in requests)==1;folder=R/'results/E1146/physical';receipts=list(folder.glob('crop_*_receipt.json'));assert len(receipts)<=10;pixels=0;selection=load('results/E1146/physical/selection.json');assert selection['source_sha256']==s['sha256'] and selection['selected_before_interval_measurement'] is True;nav=load('results/E1146/physical/navigation_receipt.json');assert nav['source_sha256']==s['sha256'] and nav['view_budget_consumed']==1;keys=set()
    with Image.open(R/s['path']) as raw:
        im=raw.convert('RGB');assert list(im.size)==[2688,3805]
        with Image.open(R/nav['path']) as navigation:assert navigation.tobytes()==im.resize(tuple(nav['size']),Image.Resampling.LANCZOS).tobytes()
        for p in receipts:
            r=load(p.relative_to(R).as_posix());assert r['source_sha256']==s['sha256'] and sha(r['path'])==r['sha256']
            key=(r['row'],r['kind']);assert key not in keys and r['row'] in ('P1','P2','P3','P4','P5') and r['kind'] in ('context','detail');keys.add(key)
            with Image.open(R/r['path']) as c:assert c.mode=='RGB' and c.tobytes()==im.crop(tuple(r['box'])).tobytes();pixels+=c.width*c.height
    panel=load('results/E1146/physical/interval_review.json');z=independent(panel);assert z==load('results/E1146/physical/assessment.json');save('results/E1146/audit.json',dict(audit='PASS',outcome=z['outcome'],request_attempts=len(requests),navigation_views=1,crop_windows=len(receipts),exact_source_pixels_compared=pixels,interval_arithmetic_independent=True,independent_paleographic_review=False,source_page='f103r',protected_reads=0));print('E1146auditPASS',z['outcome'],flush=True)
if __name__=='__main__':main()
