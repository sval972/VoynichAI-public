from pathlib import Path
from fractions import Fraction as F
import sys,json,csv,math
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/E451_preregistration.json');f=load('data/metadata/E451_completed_outputs_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);check_guard('E451_FEATURE_COVERAGE');o=Path('results/E451/v1');assert not (o/'independent_coverage_audit.json').exists()
with Path('data/raw/E437_tracing_metadata/rosettes/poly_transforms_f85v_86r.csv').open(encoding='utf8',newline='') as stream:
    reader=csv.reader(stream);header=next(reader);r=[dict(zip(header,row)) for row in reader if row[0]=='1'];assert len(r)==1;r=r[0]
scale=F(r['scale']);ox=F(r['origin_x'])+F(r['offset_dx'])+F(1,2)/scale-F(1,2);oy=F(r['origin_y'])+F(r['offset_dy'])+F(1,2)/scale-F(1,2)
v=json.loads(Path('results/E442/v1/original_frame_candidate.json').read_text(encoding='utf8'),parse_float=str)['original_source_to_target_affine_matrix'];m=[]
for row in v:
    a,b,t=map(F,row);m.append([a/scale,b/scale,a*ox+b*oy+t])
assert [[str(v) for v in row] for row in m]==load(o/'nominal_reference_center_to_Yale_center.json')['matrix_fraction'];a,b,tx=m[0];c,d,ty=m[1];det=a*d-b*c
with Image.open('data/raw/E444_TRAIN_reference/P1_uv_reference.jpg') as im:gray=np.asarray(im.convert('L')).copy()
mask=np.load(o/'reference_support.npy',allow_pickle=False);assert np.array_equal(mask,gray>16)
frames=load('results/E447/v1/working_frames.json');box=load('data/metadata/E447_preregistration.json')['target_context']['box'];s=load(o/'summary.json');count=0;maxerr=0
with np.load(o/'coverage_arrays.npz',allow_pickle=False) as arrays,np.load('results/E447/v1/fitted_candidate.npz',allow_pickle=False) as features:
    for role,frame,row in zip(['source','target'],frames,s['rows']):
        points=features[role+'_points'];ref=arrays[role+'_reference_points'];membership=arrays[role+'_support_membership'];valid=arrays[role+'_in_frame'];ns=0;no=0
        for i,(x,y) in enumerate(points):
            u=(F(str(float(x)))+F(1,2))*F(frame['original_size'][0],frame['working_size'][0])-F(1,2);v=(F(str(float(y)))+F(1,2))*F(frame['original_size'][1],frame['working_size'][1])-F(1,2)
            if role=='target':
                u+=box[0];v+=box[1];xx=(d*(u-tx)-b*(v-ty))/det;yy=(-c*(u-tx)+a*(v-ty))/det
            else:xx,yy=u,v
            err=max(abs(float(xx)-ref[i,0]),abs(float(yy)-ref[i,1]));assert err<=1e-9;maxerr=max(maxerr,err);ix=math.floor(xx+F(1,2));iy=math.floor(yy+F(1,2));ok=0<=ix<gray.shape[1] and 0<=iy<gray.shape[0];inside=bool(ok and int(gray[iy,ix])>16);assert bool(valid[i])==ok and bool(membership[i])==inside;ns+=inside;no+=not ok;count+=1
        assert row['keypoints']==len(points) and row['nominal_support_members']==ns and row['nominal_out_of_frame']==no;assert row['nominal_support_fraction']==ns/len(points)
assert s['registered_prediction_met']==(s['rows'][1]['nominal_support_fraction']<.1);assert s['support_pixels']==int(np.count_nonzero(gray>16)) and s['total_reference_pixels']==gray.size;assert 'Ran 6 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8');verify_bindings(f['bindings']);assert load('data/metadata/folio_split.json')['f85_f86']['split']=='train'
dump(o/'independent_coverage_audit.json',dict(status='pass',D3='PASS_EXACT_SUPPORT_AND_INDEPENDENT_FRACTION_COORDINATES',point_checks=count,max_coordinate_discrepancy=maxerr,nominal_frame_not_physical_unit_truth=True,Pillow_gray_decode_shared=True,no_new_detection_fit_or_view=True));print(load(o/'independent_coverage_audit.json'))
