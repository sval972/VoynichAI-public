from pathlib import Path
from datetime import datetime,timezone
from fractions import Fraction
from PIL import Image
import numpy as np
import json,hashlib,sys
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.photometric_split_oracle import threshold_from_samples
from tools.E762_independent_geometry import measurement,gates
def load(p):return json.loads((root/p).read_text())
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
checked={}
for name in ['E762_preregistration.json','E762_code_freeze.json','E757_annotation_freeze.json','E757_code_freeze.json']:
    for p,h in load('data/metadata/'+name)['bindings'].items():assert sha(p)==h,p;checked[p]=h
frozen=load('results/E762/v1/measurement_freeze.json')
for p,h in frozen['hashes'].items():assert sha(p)==h,p
q=load('results/E762/v1/scientific_qualification.json');assert q['status']=='PASS' and q['tests']==12 and q['exhaustive_arrays']==4096
reg=load('data/metadata/E762_preregistration.json');code=load('data/metadata/E762_code_freeze.json')
data=load('results/E762/v1/measurement_rows.json');summary=load('results/E762/v1/measurement_summary.json')
assert reg['utc']<q['utc']<code['utc']<data['utc']<frozen['utc']
plan=load('results/E757/v1/crop_plan_v1.json');conds=['I0','I1','I2','I3','I4','C0','C1']
assert [(r['row'],r['condition']) for r in data['records']]==[(n,c) for n in range(1,6) for c in conds]
max_error=0.0;gray_samples=0;ink_memberships=0;components=0;measurements=0;reconstructed={};hints=[]
def compare(a,b):
    global max_error
    if isinstance(a,float) or isinstance(b,float):
        err=abs(a-b);max_error=max(err,max_error);assert err<=1e-12,(a,b)
    elif isinstance(a,dict):
        assert set(a)==set(b),(set(a),set(b))
        for k in a:compare(a[k],b[k])
    elif isinstance(a,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):compare(x,y)
    else:assert a==b,(a,b)
for p in plan['rows']:
    n=p['row'];source=f'results/E757/v1/crops/row_{n:02d}.png'
    with Image.open(root/source) as im:a=np.asarray(im.convert('L'),dtype=np.int16)
    h,w=a.shape;ox,oy=p['crop'][:2]
    hint=dict(p);hint['crop']=[0,0,w,h]
    for key in ['body_hint','modifier_hint']:
        if p[key] is not None:
            x,y,xx,yy=p[key];hint[key]=[x-ox,y-oy,xx-ox,yy-oy]
    compare(data['canvas_hints'][str(n)],hint);hints.append(hint)
    for c in conds:
        if c=='I0':b=a.copy()
        elif c=='I1':b=a//2+32
        elif c=='I2':b=a//4+160
        elif c=='I3':b=a//2+120
        elif c=='I4':b=a//2+32+(64*np.arange(h)//(h-1))[:,None]
        elif c=='C0':b=np.full_like(a,160)
        else:
            b=np.pad(a,((0,0),(0,w+20)),constant_values=255);b[10:h-10,w+10:2*w+10]=0
            assert np.array_equal(b[:,:w],a)
        assert int(b.min())>=0 and int(b.max())<=255
        r=next(r for r in data['records'] if r['row']==n and r['condition']==c)
        assert r['source_path']==source and r['source_sha256']==sha(source)
        assert (r['width'],r['height'])==(b.shape[1],b.shape[0])
        assert b.astype(np.uint8).tobytes()==(root/r['L_path']).read_bytes() and sha(r['L_path'])==r['L_sha256'];gray_samples+=b.size
        values=b.ravel().tolist();t=threshold_from_samples(values)
        if t is None:
            expected=dict(ready=False,threshold=None,reason='NOT_READY_NO_CONTRAST',exact_score=None)
            assert r['adaptive'] is None and r['adaptive_mask_path'] is None
        else:
            total=Fraction(sum(v*v for v in values))-Fraction(sum(values)**2,len(values));within=Fraction(0)
            for group in [[v for v in values if v<t],[v for v in values if v>=t]]:
                within+=sum(v*v for v in group)-Fraction(sum(group)**2,len(group))
            score=len(values)*(total-within)
            expected=dict(ready=True,threshold=t,reason=None,exact_score=[score.numerator,score.denominator])
        compare(r['selection'],expected)
        for method,threshold in [('adaptive',t)]+([('fixed128',128)] if c.startswith('I') else []):
            if threshold is None:continue
            binary=b<threshold;assert binary.astype(np.uint8).tobytes()==(root/r[method+'_mask_path']).read_bytes()
            measured=measurement(b.tolist(),threshold);compare(r[method],measured)
            measurements+=1;components+=len(measured['components']);ink_memberships+=int(np.count_nonzero(binary))
            reconstructed[(n,c,method)]=measured
adaptive={c:gates(hints,[reconstructed[(n,c,'adaptive')] for n in range(1,6)]) for c in conds if c!='C0'}
fixed={c:gates(hints,[reconstructed[(n,c,'fixed128')] for n in range(1,6)]) for c in conds if c.startswith('I')}
compare(summary['adaptive_gates'],adaptive);compare(summary['fixed128_gates'],fixed)
p1=all(adaptive[c]['pass_all'] for c in conds[:5]);p2=all(not r['pass_row'] for r in fixed['I2']['rows'])
p3=all(r['selection']['threshold'] is None for r in data['records'] if r['condition']=='C0') and all(not r['pass_row'] for r in adaptive['C1']['rows'])
assert summary['P1']==('PASS' if p1 else 'FAIL') and summary['P2']==('PASS_DIAGNOSTIC' if p2 else 'FAIL') and summary['P3']==('PASS_EXPECTED_REFUSALS' if p3 else 'FAIL')
for tag in ['E762_qualification_v1','E762_measure_v1']:
    g=load('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
r=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_CORRECTNESS',P1=summary['P1'],P2=summary['P2'],P3=summary['P3'],
 checked_bindings=len(checked),cases=35,measurements=measurements,components=components,ink_memberships=ink_memberships,
 exact_derived_L_samples=int(gray_samples),max_float_error=max_error,float_tolerance=1e-12,
 producer_imports=False,independent_method='NumPy transforms, direct within-class rational SSE, union-find and rational gates',
 shared_assumptions='Pillow L/PNG codec, primed E757 hints, Python runtime; not external peer review',
 no_native_or_protected_body=True,views=0,original_sources_unchanged=True,scope_closed=True)
with (root/'results/E762/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(r))
