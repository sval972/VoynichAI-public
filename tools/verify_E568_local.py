from pathlib import Path
import sys,math
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for path in ['data/metadata/E568_local_binding.json','data/metadata/E568_local_output_freeze.json']:verify_bindings(load(path)['bindings'])
check_guard('E568_EXACT_PRIMARY_FRAME_LOCAL_SUPPORT');p=load('data/metadata/E568_local_binding.json');g=load('data/metadata/E568_geometry_binding.json');o=load('results/E568/local_support.json');B=load('results/E564/v1/original_frame_candidate.json')['original_source_to_target_affine_matrix'];C=load('results/E566/local_geometric_support.json')['annotation_to_optical_candidate_matrix'];center=p['fixed_primary_center'];old=load('data/metadata/E567_preregistration.json');count=0
def near(a,b):assert abs(a-b)<=1e-8,(a,b)
def point(m,v):return [r[0]*v[0]+r[1]*v[1]+r[2] for r in m]
def origin(v,f):return [(float(x)+.5)*(f['original_size'][j]/f['working_size'][j])-.5 for j,x in enumerate(v)]
def quantile(values,t):
    if not values:return None
    a=sorted(values);pos=(len(a)-1)*t;lo=math.floor(pos);hi=math.ceil(pos);return a[lo]+(a[hi]-a[lo])*(pos-lo)
for spec,state,row in zip(g['sources'],load('results/E568/geometry/summary.json')['rows'],o['rows']):
    assert spec['identity']==state['identity']==row['identity']
    if not state['candidate_geometry_accepted']:assert row['status']=='NOT_EVALUATED_GLOBAL_MAP_REFUSED' and not row['local_pass'] and row['no_crop_or_view'];continue
    frames=load(spec['root']+'/working_frames.json');F=load(spec['root']+'/original_frame_candidate.json')['original_source_to_target_affine_matrix'];J=[[sum(B[i][k]*F[k][j] for k in range(2)) for j in range(2)]+[sum(B[i][k]*F[k][2] for k in range(2))+B[i][2]] for i in range(2)];a,b,tx=F[0];c,d,ty=F[1];det=a*d-b*c;inv=[[d/det,-b/det],[-c/det,a/det]];chain=[[sum(inv[i][k]*C[k][j] for k in range(2)) for j in range(2)]+[sum(inv[i][k]*(C[k][2]-[tx,ty][k]) for k in range(2))] for i in range(2)]
    for expected,actual in [(J,row['new_to_primary_matrix']),(chain,row['annotation_to_new_candidate_matrix'])]:
        for r,s in zip(expected,actual):
            for x,y in zip(r,s):near(x,y)
    expected=[]
    with np.load(spec['root']+'/fitted_candidate.npz',allow_pickle=False) as data:
        for index in data['check_indices'].tolist():
            source=origin(data['matched_source'][index],frames[0]);observed=point(B,origin(data['matched_target'][index],frames[1]));prediction=point(B,point(F,source));dx,dy=observed[0]-center[0],observed[1]-center[1];distance=dx*dx+dy*dy
            if distance<=250**2:expected.append(dict(index=index,residual=math.hypot(prediction[0]-observed[0],prediction[1]-observed[1]),quadrant=int(dx>=0)+2*int(dy>=0),distance=distance))
    support=row['support'];assert len(expected)==support['check_pairs']==len(support['selected_check_rows']);res=[];quads=set()
    for e,s in zip(expected,support['selected_check_rows']):assert e['index']==s['match_index'] and e['quadrant']==s['quadrant'];near(e['residual'],s['residual_target_original_pixels']);near(e['distance'],s['distance_squared_to_center']);res.append(e['residual']);quads.add(e['quadrant'])
    p95=quantile(res,.95);mx=max(res) if res else None;gates=dict(at_least8_check_pairs=len(res)>=8,at_least3_quadrants=len(quads)>=3,p95_at_most3=p95 is not None and p95<=3,max_at_most6=mx is not None and mx<=6);assert gates==support['gates'] and row['local_pass']==all(gates.values());count+=len(res)
    if row['local_pass']:
        for kind,actual in row['mapped_boxes'].items():
            x0,y0,x1,y1=old['source_'+kind+'_box'];corners=[point(chain,[x,y]) for x,y in [(x0-.5,y0-.5),(x1-.5,y0-.5),(x1-.5,y1-.5),(x0-.5,y1-.5)]];enclosure=[math.floor(min(v[0] for v in corners)+.5),math.floor(min(v[1] for v in corners)+.5),math.ceil(max(v[0] for v in corners)+.5),math.ceil(max(v[1] for v in corners)+.5)];assert enclosure==actual['containing_pixel_box']
assert o['P4']==all(r['local_pass'] for r in o['rows']);dump(Path('results/E568/independent_local_support_audit.json'),dict(status='pass_scoped_exact_reexpression_local_support',P4=o['P4'],selected_check_rows=count,independent_scalar_two_step_primary_coordinates_inverse_and_bounds=True,no_approximate_scale_or_point_exclusion=True,no_crop_prepared_or_viewed=True));print(dict(status='pass',P4=o['P4'],checks=count))
