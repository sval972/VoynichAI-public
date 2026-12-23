"""Independent array/union-find/ratio reconstruction of all actual control cases."""
from pathlib import Path
from datetime import datetime,timezone
from fractions import Fraction
from PIL import Image
import numpy as np
import json,hashlib,math,sys
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.spatial_component_oracle import oracle_components
def load(p):return json.loads((root/p).read_text())
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s)
checked={}
for name in ['E757_preregistration.json','E757_annotation_freeze.json','E757_qualification_code_freeze.json','E757_code_freeze.json']:
    for p,h in load('data/metadata/'+name)['bindings'].items():assert sha(p)==h,p;checked[p]=h
freeze=load('results/E757/v1/measurement_freeze.json')
for p,h in freeze['hashes'].items():assert sha(p)==h,p
reg=load('data/metadata/E757_preregistration.json');annotation=load('data/metadata/E757_annotation_freeze.json')
code=load('data/metadata/E757_code_freeze.json');qualification=load('results/E757/v1/scientific_qualification.json')
data=load('results/E757/v1/measurement_rows.json');summary=load('results/E757/v1/measurement_summary.json')
assert stamp(reg['utc'])<stamp(annotation['utc'])<stamp(qualification['utc'])<stamp(code['utc'])<stamp(data['utc'])
assert qualification['status']=='PASS' and qualification['patterns']==65536 and qualification['components_checked']==103696
assert load('results/E757/v1/unit_test_result.json')['tests']==14
assert load('results/E757/v1/gate_fixture_result.json')['tests']==8
plan=load('results/E757/v1/crop_plan_v1.json');obs=load('results/E757/v1/annotation_observations.json')
assert sum(v['views'] for v in obs['views'])==6 and len(obs['row_observations'])==5
assert not obs['crop_or_hint_rectangles_changed_after_views']
source=np.asarray(Image.open(root/plan['source']))
assert sha(plan['source'])==plan['source_sha256']==data['source_sha256']==freeze['source_sha256']
assert data['thresholds']==[128,64,192] and [r['row'] for r in data['rows']]==[1,2,3,4,5]
components_checked=0;ink_samples=0;crop_channels=0;max_float_error=0.0;independent={}
def compare(a,b):
    global max_float_error
    if isinstance(a,float) or isinstance(b,float):
        assert isinstance(a,(int,float)) and isinstance(b,(int,float))
        error=abs(a-b);max_float_error=max(max_float_error,error);assert error<=1e-12,(a,b)
    elif isinstance(a,dict):
        assert set(a)==set(b),(set(a),set(b))
        for k in a:compare(a[k],b[k])
    elif isinstance(a,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):compare(x,y)
    else:assert a==b,(a,b)
def shifted(box,origin):return [box[0]+origin[0],box[1]+origin[1],box[2]+origin[0],box[3]+origin[1]]
def iou(a,b):
    left=max(a[0],b[0]);top=max(a[1],b[1]);right=min(a[2],b[2]);bottom=min(a[3],b[3])
    intersection=max(0,right-left)*max(0,bottom-top)
    total=(a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-intersection
    return Fraction(intersection,total)
for r,p in zip(data['rows'],plan['rows']):
    assert r['row']==p['row'] and r['label']==p['label'] and r['source_origin']==p['crop'][:2]
    assert sha(r['crop_path'])==r['crop_sha256'] and sha(r['L_path'])==r['L_sha256']
    x0,y0,x1,y1=p['crop'];crop=np.asarray(Image.open(root/r['crop_path']))
    assert np.array_equal(crop,source[y0:y1,x0:x1]);crop_channels+=crop.size
    gray=np.asarray(Image.open(root/r['crop_path']).convert('L'));h,w=gray.shape
    assert gray.tobytes()==(root/r['L_path']).read_bytes()
    for t in [128,64,192]:
        m=r['measurements'][str(t)];mask=gray<t;binary=mask.astype(np.uint8).tobytes()
        assert binary==(root/m['mask_path']).read_bytes() and sha(m['mask_path'])==m['mask_sha256']
        found=oracle_components(mask.tolist());compare(m['components'],found);components_checked+=len(found)
        ink_samples+=int(np.count_nonzero(mask))
        biggest=sorted(found,key=lambda c:(-c['area'],c['bbox'][1],c['bbox'][0]))[0] if found else None
        candidates=[c['id'] for c in found if c is not biggest and c['area']>=4 and Fraction(c['area'],biggest['area'])<=Fraction(1,5)]
        height=biggest['bbox'][3]-biggest['bbox'][1] if biggest else 0
        relative=None
        if biggest is not None and len(candidates)==1:
            dot=found[candidates[0]];n=dot['area'];bx,by,ex,ey=biggest['bbox']
            relative=[float(Fraction(dot['centroid_twice_numerator'][0]-2*n*bx,2*n*(ex-bx))),
                      float(Fraction(dot['centroid_twice_numerator'][1]-2*n*by,2*n*(ey-by)))]
        expected=dict(threshold=t,width=w,height=h,components=found,body_id=biggest['id'] if biggest else None,
                      body_height=height,body_height_ready=height>=20,candidate_ids=candidates,relative_xy=relative,
                      mask_path=m['mask_path'],mask_sha256=m['mask_sha256'])
        compare(m,expected);independent[(r['row'],t)]=expected
gates={}
for t in [128,64,192]:
    cases=[];ys=[]
    for p in plan['rows']:
        m=independent[(p['row'],t)];fail=[];overlap=Fraction(0,1)
        if m['body_height']<20:fail.append('BODY_HEIGHT')
        if m['body_id'] is None:fail.append('NO_BODY')
        else:
            overlap=iou(shifted(m['components'][m['body_id']]['bbox'],p['crop'][:2]),p['body_hint'])
            if overlap<Fraction(1,2):fail.append('BODY_HINT_IOU')
        expected_count=1 if p['row']<5 else 0
        if len(m['candidate_ids'])!=expected_count:fail.append('CANDIDATE_COUNT')
        if p['row']<5:
            if len(m['candidate_ids'])==1:
                b=shifted(m['components'][m['candidate_ids'][0]]['bbox'],p['crop'][:2]);hint=p['modifier_hint']
                if b[0]<hint[0] or b[1]<hint[1] or b[2]>hint[2] or b[3]>hint[3]:fail.append('MODIFIER_HINT_CONTAINMENT')
                ys.append(m['relative_xy'][1])
                if p['row']<4 and m['relative_xy'][0]<=0.5:fail.append('DOT_NOT_RIGHT_HALF')
            else:ys.append(None)
        cases.append(dict(row=p['row'],pass_row=not fail,failures=fail,
                          body_hint_iou=dict(numerator=overlap.numerator,denominator=overlap.denominator),
                          candidates=len(m['candidate_ids']),relative_xy=m['relative_xy']))
    order=len(ys)==4 and None not in ys and all(ys[i]<ys[i+1] for i in range(3))
    gates[str(t)]=dict(pass_all=all(c['pass_row'] for c in cases) and order,strict_vertical_order=order,rows=cases)
compare(summary['gates'],gates)
assert summary['P2']==('PASS_PRINTED_CONTROL_ONLY' if gates['128']['pass_all'] else 'FAIL_PRINTED_CONTROL_GATE')
assert summary['P3']==('PASS_BOTH_SENSITIVITIES_PRINTED_CONTROL_ONLY' if all(gates[str(t)]['pass_all'] for t in [64,192]) else 'FAIL_SENSITIVITY_GATE')
for tag in ['E757_crops_v1','E757_crops_audit_v1','E757_qualification_v1','E757_gate_fixtures_v1','E757_measure_v1']:
    g=load('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
r=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS',P1=summary['P1'],P2=summary['P2'],P3=summary['P3'],
       checked_bindings=len(checked),threshold_cases=15,actual_components_checked=components_checked,ink_memberships_checked=ink_samples,
       exact_crop_channel_values=crop_channels,max_relative_float_error=max_float_error,float_tolerance=1e-12,
       producer_imports=False,independent_method='NumPy arrays, union-find and rational geometry/gates',
       shared_assumptions='Pillow L conversion, original image/annotations; same-agent human reading',
       views=6,no_native_or_protected_body=True,external_peer_review=False,scope_closed=True)
with (root/'results/E757/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(r))
