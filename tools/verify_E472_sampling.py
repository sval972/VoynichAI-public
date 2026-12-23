from pathlib import Path
from fractions import Fraction as F
import sys,math
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E472_preregistration.json')
f=load('data/metadata/E472_completed_outputs_binding_v1.json')
verify_bindings(p['bindings']);verify_bindings(f['bindings']);check_guard('E472_SAMPLING_CONTROLS')
o=Path('results/E472/v1');assert not (o/'independent_sampling_audit.json').exists()
source=np.load(o/'source.npy',allow_pickle=False)
assert source.shape==(128,128,3) and source.dtype==np.uint8
for y in range(128):
    for x in range(128):assert list(source[y,x])==[x,y,x+y]
summary=load(o/'summary.json');maxerr=0.;checked=0
for c,row in zip(p['cases'],summary['cases']):
    assert c['name']==row['name'] and row['outcome']==c['expected']
    origin,along,across=([F(v) for v in c[k]] for k in ['origin','along','across'])
    valid=sum(v*v for v in along)==sum(v*v for v in across)==1 and sum(a*b for a,b in zip(along,across))==0
    coordinates=[]
    for i in range(24):
        for j in range(32):
            q=[origin[k]+F(2*j+1,2)*along[k]+F(2*i+1,2)*across[k] for k in range(2)]
            valid=valid and all(F(1,2)<=v<=F(255,2) for v in q);coordinates.append(q)
    assert valid==(c['expected']=='pass')
    if not valid:
        assert not (o/(c['name']+'.npz')).exists();continue
    with np.load(o/(c['name']+'.npz'),allow_pickle=False) as arrays:
        pixels=arrays['rgb_float64'];coords=arrays['source_edge_coordinates']
        assert pixels.shape==coords.shape[:2]+(3,) and coords.shape==(24,32,2)
        for index,q in enumerate(coordinates):
            i,j=divmod(index,32);x,y=[v-F(1,2) for v in q]
            xl,yt=math.floor(x),math.floor(y);xr,yb=min(xl+1,127),min(yt+1,127)
            fx,fy=x-xl,y-yt
            expected=[sum(w*int(source[yy,xx,k]) for xx,yy,w in
                           [(xl,yt,(1-fx)*(1-fy)),(xr,yt,fx*(1-fy)),
                            (xl,yb,(1-fx)*fy),(xr,yb,fx*fy)])
                      for k in range(3)]
            for value,target in zip(list(coords[i,j])+list(pixels[i,j]),q+expected):
                error=abs(float(value)-float(target));maxerr=max(maxerr,error);checked+=1
                assert error<=p['maximum_error']
assert 'Ran 8 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8')
verify_bindings(f['bindings'])
dump(o/'independent_sampling_audit.json',dict(status='pass',cases=6,positive_cases=4,
     refused_cases=2,scalar_coordinate_and_intensity_checks=checked,
     source_scalar_checks=128*128*3,maximum_error=maxerr,manual_views=0,
     exact_rational_scalar_reconstruction=True,native_geometry_not_qualified=True))
print(load(o/'independent_sampling_audit.json'))
