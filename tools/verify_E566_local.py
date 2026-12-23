from pathlib import Path
import sys,math
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for s in ['data/metadata/E566_preregistration.json','data/metadata/E566_output_freeze.json']:verify_bindings(load(s)['bindings'])
check_guard('E566_FIXED_LOCAL_GEOMETRIC_SUPPORT');p=load('data/metadata/E566_preregistration.json');o=load('results/E566/local_geometric_support.json');maps={m['identity']:m for m in p['maps']};matrices={k:load(m['root']+'/original_frame_candidate.json')['original_source_to_target_affine_matrix'] for k,m in maps.items()}
def near(x,y):assert abs(x-y)<=1e-8,(x,y)
def original(point,frame):return [(float(v)+.5)*(frame['original_size'][j]/frame['working_size'][j])-.5 for j,v in enumerate(point)]
def mapped(matrix,point):return [row[0]*point[0]+row[1]*point[1]+row[2] for row in matrix]
def quantile(values,t):
    if not values:return None
    s=sorted(values);a=(len(s)-1)*t;lo=math.floor(a);hi=math.ceil(a);return s[lo]+(s[hi]-s[lo])*(a-lo)
annotation=matrices['annotation_to_primary'];optical=matrices['optical_to_primary'];a,b,tx=optical[0];c,d,ty=optical[1];det=a*d-b*c;inverse=[[d/det,-b/det],[-c/det,a/det]];chain=[[sum(inverse[i][k]*annotation[k][j] for k in range(2)) for j in range(2)]+[sum(inverse[i][k]*(annotation[k][2]-[tx,ty][k]) for k in range(2))] for i in range(2)]
for row,expected in zip(o['annotation_to_optical_candidate_matrix'],chain):
    for x,y in zip(row,expected):near(x,y)
centers={}
for t,s in zip(p['targets'],o['centers']):
    x0,y0,x1,y1=t['conditional_box'];center=[(x0+x1-1)/2,(y0+y1-1)/2];primary=mapped(annotation,center);assert center==s['annotation_pixel_center'] and t['annotation_id']==s['annotation_id'];centers[t['annotation_id']]=primary
    for x,y in zip(primary,s['primary_center']):near(x,y)
    for x,y in zip(mapped(chain,center),s['candidate_optical_center']):near(x,y)
total=0;grades={}
for r in o['rows']:
    m=maps[r['map_identity']];matrix=matrices[r['map_identity']];frames=load(m['root']+'/working_frames.json');center=centers[r['annotation_id']];expected=[]
    with np.load(m['root']+'/fitted_candidate.npz',allow_pickle=False) as data:
        for index in data['check_indices'].tolist():
            source=original(data['matched_source'][index],frames[0]);target=original(data['matched_target'][index],frames[1]);dx,dy=target[0]-center[0],target[1]-center[1];distance=dx*dx+dy*dy
            if distance<=p['radius_primary_original_pixels']**2:
                prediction=mapped(matrix,source);residual=math.hypot(prediction[0]-target[0],prediction[1]-target[1]);expected.append(dict(match_index=index,source=source,target=target,prediction=prediction,distance=distance,quadrant=int(dx>=0)+2*int(dy>=0),residual=residual))
    assert len(expected)==len(r['selected_check_rows'])==r['check_pairs'];res=[];quadrants=set()
    for e,s in zip(expected,r['selected_check_rows']):
        assert e['match_index']==s['match_index'] and e['quadrant']==s['quadrant'];quadrants.add(e['quadrant']);res.append(e['residual']);near(e['residual'],s['residual_target_original_pixels']);near(e['distance'],s['distance_squared_to_center'])
        for k,v in [('source','source_original'),('target','observed_target_original'),('prediction','predicted_target_original')]:
            for x,y in zip(e[k],s[v]):near(x,y)
    med=quantile(res,.5);p95=quantile(res,.95);mx=max(res) if res else None
    for x,y in [(med,r['median_primary_pixels']),(p95,r['p95_primary_pixels']),(mx,r['max_primary_pixels'])]:
        assert (x is None)==(y is None)
        if x is not None:near(x,y)
    gates=dict(at_least8_check_pairs=len(res)>=8,at_least3_quadrants=len(quadrants)>=3,p95_at_most3=p95 is not None and p95<=3,max_at_most6=mx is not None and mx<=6);assert gates==r['gates'] and len(quadrants)==r['quadrants'];passed=all(gates.values());assert (r['status']=='PASS_LOCAL_CONTEXT_LOCATION_SUPPORT')==passed;grades[(r['map_identity'],r['annotation_id'])]=passed;total+=len(res)
assert o['P1']==all(grades[('annotation_to_primary',t['annotation_id'])] for t in p['targets']) and o['P2']==all(grades[('optical_to_primary',t['annotation_id'])] for t in p['targets']);dump(Path('results/E566/independent_local_geometry_audit.json'),dict(status='pass_scoped_local_support_and_coordinate_composition',target_map_neighborhoods=6,selected_check_rows=total,independent_scalar_coordinate_membership_residual_quantile_and_inverse_checks=True,tolerance=1e-8,no_new_pixels_or_point_exclusion=True));print(dict(status='pass',selected_check_rows=total))
