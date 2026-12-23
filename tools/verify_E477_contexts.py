from pathlib import Path
from fractions import Fraction as F
import sys,json,math,time
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E477_preregistration.json');f=load('data/metadata/E477_completed_outputs_binding_v1.json')
verify_bindings(p['bindings']);verify_bindings(f['bindings']);check_guard('E477_ORIENTED_CONTEXTS')
o=Path('results/E477/v1');assert not (o/'independent_context_audit.json').exists()
start=time.monotonic()
def mat(rows):return [[F(v) for v in row] for row in rows]+[[F(0),F(0),F(1)]]
def mul(a,b):return [[sum((a[i][k]*b[k][j] for k in range(3)),F(0)) for j in range(3)] for i in range(3)]
def point(m,q):return [sum((m[i][j]*F(q[j]) for j in range(2)),m[i][2]) for i in range(2)]
maps=[mat(json.loads(Path(v).read_text(encoding='utf8'),parse_float=str)['original_source_to_target_affine_matrix'])
      for v in p['matrix_paths']]
center=mul(mul(maps[2],maps[1]),maps[0])
assert [[str(v) for v in row] for row in center[:2]]==p['center_matrix_fraction']
edge=mul(mul(mat([[1,0,'1/2'],[0,1,'1/2']]),center),mat([[1,0,'-1/2'],[0,1,'-1/2']]))
polys={v['id']:[[float(x) for x in point(edge,q)] for q in v['source_vertices_fraction']]
       for v in load('results/E438/v1/mapped_records.json')}
raw=load('results/E470/v1/all_numeric_vector_ledger.json');frames=[];normal=[0.]
for v in raw:
    flat=list(map(F,v['endpoints_fraction']))
    a,e=point(edge,flat[:2]),point(edge,flat[2:])
    a=list(map(float,a));e=list(map(float,e));dx,dy=e[0]-a[0],e[1]-a[1]
    length=abs(complex(dx,dy));u=[dx/length,dy/length];n=[-u[1],u[0]]
    local=[]
    for q in polys.get(v['gallow_id'],[]):
        x,y=q[0]-a[0],q[1]-a[1];local.append([x*u[0]+y*u[1],x*n[0]+y*n[1]])
    normal.extend(q[1] for q in local);frames.append((v,a,length,u,n,local))
top,bottom=math.floor(min(normal))-24,math.ceil(max(normal))+24
assert [top,bottom]==p['plan']['shared_normal_bounds']
rows=load(o/'complete_context_ledger.json');labels=load('results/E473/v1/complete_weak_label_ledger.json')['vectors']
with Image.open(p['original']) as im:
    im.load();assert im.mode=='RGB' and im.size==(7925,7268);rgb=np.asarray(im).copy()
coordinate_error=0.;pixel_error=0.;pixel_count=0;accepted=0
for (v,a,length,u,n,local),plan,row,label in zip(frames,p['plan']['plans'],rows,labels):
    assert time.monotonic()-start<300
    left=math.floor(min([0.,length]+[q[0] for q in local]))-24
    right=math.ceil(max([0.,length]+[q[0] for q in local]))+24
    width,height=right-left,bottom-top
    origin=[a[k]+left*u[k]+top*n[k] for k in range(2)]
    corners=[[origin[k]+x*u[k]+y*n[k] for k in range(2)]
             for x,y in [(.5,.5),(width-.5,.5),(width-.5,height-.5),(.5,height-.5)]]
    contained=all(.5<=q[0]<=7924.5 and .5<=q[1]<=7267.5 for q in corners)
    assert plan['local_integer_bounds']==[left,top,right,bottom] and plan['size']==[width,height]
    assert plan['contained']==contained and row['plan']==plan
    assert plan['source_ordinal']==v['source_index']==label['source_ordinal']
    assert plan['token_index']==v['token_index']==label['tokenIdx'] and plan['gallow_id']==v['gallow_id']
    assert row['weak_source_token']==label['token'] and row['annotation_source_tag']==label['source']
    for field,values in [('origin',origin),('along',u),('across',n),('baseline_a',a)]:
        assert max(abs(x-y) for x,y in zip(plan[field],values))<=1e-10
    assert abs(plan['baseline_length']-length)<=1e-10
    assert np.max(np.abs(np.asarray(plan['source_center_corners'])-np.asarray(corners)))<=1e-10
    if not contained:
        assert row['artifact'] is None and row['pixel_count']==0;continue
    accepted+=1
    with np.load(row['artifact'],allow_pickle=False) as arrays:
        image=arrays['rgb_float64'];xy=arrays['source_edge_coordinates']
        assert image.dtype==xy.dtype==np.float64 and image.shape==(height,width,3) and xy.shape==(height,width,2)
        assert row['pixel_count']==height*width
        for i in range(height):
            for j in range(width):
                q=[origin[k]+(j+.5)*u[k]+(i+.5)*n[k] for k in range(2)]
                ce=max(abs(x-y) for x,y in zip(q,xy[i,j]));coordinate_error=max(coordinate_error,ce)
                x,y=q[0]-.5,q[1]-.5;xl,yt=math.floor(x),math.floor(y)
                xr,yb=min(xl+1,7924),min(yt+1,7267);fx,fy=x-xl,y-yt
                for k in range(3):
                    value=math.fsum([float(rgb[yt,xl,k])*(1-fx)*(1-fy),
                                     float(rgb[yt,xr,k])*fx*(1-fy),
                                     float(rgb[yb,xl,k])*(1-fx)*fy,
                                     float(rgb[yb,xr,k])*fx*fy])
                    pe=abs(value-float(image[i,j,k]));pixel_error=max(pixel_error,pe)
                pixel_count+=1
assert coordinate_error<=1e-8 and pixel_error<=1e-8
s=load(o/'summary.json');assert len(rows)==47 and s['accepted']==accepted and s['refused']==47-accepted
assert s['total_sampled_pixels']==pixel_count
assert 'Ran 16 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8')
assert load('data/metadata/folio_split.json')['f85_f86']['split']=='train'
verify_bindings(f['bindings'])
dump(o/'independent_context_audit.json',dict(status='pass',contexts=47,accepted=accepted,
 pixels_scalar_audited=pixel_count,coordinate_scalars=2*pixel_count,intensity_scalars=3*pixel_count,
 maximum_coordinate_error=coordinate_error,maximum_intensity_error=pixel_error,
 exact_chain_and_independent_geometry_verified=True,manual_views=0,
 physical_word_or_reading_truth=False,body_seconds=time.monotonic()-start))
print(load(o/'independent_context_audit.json'))
