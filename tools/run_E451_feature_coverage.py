from pathlib import Path
from fractions import Fraction as F
import sys,json,subprocess,time,math
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.annotation_frame_map import selected_transform,forward
from tools.E443_fixed_projection import edge_matrix,project
from src.imaging.feature_support_coverage import support,membership,original_points
p=load('data/metadata/E451_preregistration.json');verify_bindings(p['bindings']);start=time.monotonic();o=Path('results/E451/v1');o.mkdir(parents=True,exist_ok=False)
q=subprocess.run([sys.executable,'-m','unittest','tests.test_feature_support_coverage'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 6 tests' in q.stderr
t=selected_transform(Path('data/raw/E437_tracing_metadata/rosettes/poly_transforms_f85v_86r.csv').read_text(encoding='utf8'),1)
c=json.loads(Path('results/E442/v1/original_frame_candidate.json').read_text(encoding='utf8'),parse_float=str)['original_source_to_target_affine_matrix'];edge=edge_matrix(c)
basis=[]
for x,y in [(0,0),(1,0),(0,1)]:
    z=project([forward([F(x)+F(1,2),F(y)+F(1,2)],t)],edge)[0];basis.append([v-F(1,2) for v in z])
m=[[basis[1][k]-basis[0][k],basis[2][k]-basis[0][k],basis[0][k]] for k in [0,1]];mat=np.array([[float(v) for v in r] for r in m]);hom=np.vstack([mat,[0,0,1]]);inv=np.linalg.inv(hom)
dump(o/'nominal_reference_center_to_Yale_center.json',dict(matrix_fraction=[[str(v) for v in r] for r in m],matrix_estimated_float=mat.tolist(),nominal_not_checked_reference_frame=True))
with Image.open('data/raw/E444_TRAIN_reference/P1_uv_reference.jpg') as im:mask=support(np.asarray(im.convert('L')).copy(),p['threshold'])
np.save(o/'reference_support.npy',mask)
frames=load('results/E447/v1/working_frames.json');pr=load('data/metadata/E447_preregistration.json');rows=[];arrays={}
with np.load('results/E447/v1/fitted_candidate.npz',allow_pickle=False) as d:
    for key,frame in zip(['source','target'],frames):
        points=d[key+'_points'];original=original_points(points,frame['original_size'],frame['working_size'],(0,0) if key=='source' else pr['target_context']['box'][:2]);reference=original if key=='source' else original@inv[:2,:2].T+inv[:2,2];inside,valid=membership(reference,mask);arrays[key+'_reference_points']=reference;arrays[key+'_support_membership']=inside;arrays[key+'_in_frame']=valid;rows.append(dict(role=key,keypoints=len(points),nominal_support_members=int(inside.sum()),nominal_support_fraction=float(inside.mean()),nominal_out_of_frame=int((~valid).sum())))
np.savez_compressed(o/'coverage_arrays.npz',**arrays);met=rows[1]['nominal_support_fraction']<p['strong_competition_maximum_target_fraction_strict'];dump(o/'summary.json',dict(status='pass_execution',D1='PASS_6_FIXTURES_AND_FROZEN_SOURCE_SCOPE',D2='SUPPORTED_STRONG_NOMINAL_COMPETITION' if met else 'FAIL_STRONG_COMPETITION_PREDICTION',registered_prediction_met=met,rows=rows,support_pixels=int(mask.sum()),total_reference_pixels=int(mask.size),reference_support_fraction=float(mask.mean()),nominal_coordinate_history_unknown=True,no_new_features_fit_views_or_glyph_truth=True,body_seconds=time.monotonic()-start));print(load(o/'summary.json'))
