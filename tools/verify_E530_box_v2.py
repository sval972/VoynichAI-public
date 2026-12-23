from pathlib import Path
from itertools import product,combinations
import sys,math,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E530_preregistration_v2.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E530_output_binding_v2.json')['bindings']);o=Path('results/E530/v2');cases=load(o/'complete_finite_boxes.json');expected=[]
for den,maxdim in [(1,4),(2,3)]:
 for w,h in product(range(1,maxdim+1),repeat=2):
  for xx,yy in product(combinations([v/den for v in range(w*den+1)],2),combinations([v/den for v in range(h*den+1)],2)):expected.append((den,w,h,[xx[0],yy[0],xx[1],yy[1]]))
assert len(cases)==len(expected)==1556
for r,(den,w,h,box) in zip(cases,expected):
 assert r['denominator']==den and r['width']==w and r['height']==h and r['box']==box;x0,y0,x1,y1=box;true_pixels={(x,y) for x in range(w) for y in range(h) if min(x+1,x1)>max(x,x0) and min(y+1,h-y0)>max(y,h-y1)};b=r['result']['containing_pixel_box'];returned={(x,y) for x in range(b[0],b[2]) for y in range(b[1],b[3])};assert true_pixels==returned and r['result']['continuous_top_bbox']==[x0,h-y1,x1,h-y0]
source=load('results/E528/v2/TRAIN_serialization_and_geometry_readiness.json');saved=load(o/'all_TRAIN_candidate_boxes.json');assert len(source)==len(saved)==640
for a,b in zip(source,saved):
 assert b['annotation_id']==a['annotation_id'] and b['image_id']==a['image_id'] and b['page']==a['image_identity_gate']['page'];box=a['result'].get('bbox');angle=a['result'].get('rotation_numeric');m=a['image_identity_gate']['source_metadata'];w=int(m['width']);h=int(m['height']);supported=box is not None and angle==0 and 0<=box[0]<box[2]<=w and 0<=box[1]<box[3]<=h;assert (b['status']=='SUPPORTED_CANDIDATE_ONLY')==supported
 if supported:
  x0,y0,x1,y1=box;result=b['result'];assert result['continuous_top_bbox']==[x0,h-y1,x1,h-y0] and result['containing_pixel_box']==[math.floor(x0),math.floor(h-y1),math.ceil(x1),math.ceil(h-y0)]
def key(r):
 m=re.fullmatch('f([1-9][0-9]*)([rv])([1-9][0-9]*)?',r['page']);return int(m[1]),['r','v'].index(m[2]),int(m[3] or '0'),int(r['image_id']),int(r['annotation_id'])
eligible=sorted([r for r in saved if r['status']=='SUPPORTED_CANDIDATE_ONLY'],key=key);assert load(o/'frozen_first_future_raster_candidate.json')['candidates']==eligible[:1];dump(o/'independent_pixel_intersection_audit.json',dict(status='pass',finite_cases=1556,TRAIN_domains=640,complete_pixel_unit_square_oracle=True,future_selection_checked=True,no_raster_or_frame_verified=True))

assert sum(n*(n+1)//2 for n in range(1,5))**2==400
assert sum((2*n)*(2*n+1)//2 for n in range(1,4))**2==1156
