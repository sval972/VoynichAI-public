from pathlib import Path
import sys,math,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np,cv2
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.affine_frame_registration import prepare_pair
p=load('data/metadata/E563_preregistration.json');f=load('data/metadata/E563_output_freeze.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);o=Path('results/E563/v1');assert not (o/'independent_registration_audit.json').exists();runtime=load('data/metadata/E563_runtime.json');assert cv2.__version__==runtime['cv2_version']
for r in runtime['native_extensions']:assert hashlib.sha256(Path(r['path']).read_bytes()).hexdigest()==r['sha256']
replays=0;comparisons=0;out=[]
def quantile(values,q):
    v=sorted(values);pos=(len(v)-1)*q;lo=math.floor(pos);hi=math.ceil(pos);return v[lo]+(v[hi]-v[lo])*(pos-lo)
def close(a,b):
    assert (a is None)==(b is None)
    if a is not None:assert abs(a-b)<=1e-10
for name in p['cases']:
    r=o/name;row=load(r/'metrics.json')
    with Image.open(row['source_path']) as im:
        assert im.n_frames==1;rawpixels=np.asarray(im,dtype=np.uint16).copy()
    with Image.open(row['target_path']) as im:assert im.mode=='RGB';target=np.asarray(im.convert('L')).copy()
    from tools.E563_control_cases import control_cases
    planted={x[0]:x for x in control_cases()}[name][1].astype(np.uint16)*211+1234;assert np.array_equal(rawpixels,planted) and rawpixels.shape==target.shape==(512,512) and sha(row['source_path'])==row['source_sha256'] and sha(row['target_path'])==row['target_sha256']
    values=sorted(int(x) for line in rawpixels for x in line);low_rank=(len(values)-1)//100;high_rank=((len(values)-1)*99+99)//100;low=values[low_rank];high=values[high_rank]
    if row['status']=='REFUSED_FIXED_CONTRAST_FLAT':
        assert name=='negative_blank' and high==low and not row['positive'] and row['registered_prediction_met'];out.append(dict(case=name,status=row['status'],prediction_met=True));continue
    expected=[[min(high-low,max(0,int(v)-low))*255//(high-low) for v in line] for line in rawpixels]
    with Image.open(row['working_source_path']) as im:assert im.mode=='L';source=np.asarray(im).copy()
    assert np.array_equal(source,expected) and row['tone']['low_value']==low and row['tone']['high_value']==high and row['tone']['low_rank']==low_rank and row['tone']['high_rank']==high_rank and sha(row['working_source_path'])==row['working_source_sha256']
    frozen=load(r/'fit_before_checks.json');assert frozen['check_metrics_not_yet_evaluated'] and frozen['fit_uses_even_grid_cells_only'];assert sha(frozen['candidate_path'])==frozen['sha256']==row['candidate_sha256'];replay=prepare_pair(source,target)
    with np.load(r/'fitted_candidate.npz',allow_pickle=False) as data:
        b={k:data[k].copy() for k in data.files}
    assert set(b)==set(replay)
    for key in b:assert np.array_equal(b[key],replay[key]),name+': '+key;replays+=1
    a=b['matched_source'];targetpts=b['matched_target'];m=b['matrix'];fi=b['fit_indices'];ci=b['check_indices'];cells=[];fit=[];check=[]
    for i,(x,y) in enumerate(a):
        cx=min(3,max(0,int(math.floor(4*x/512))));cy=min(3,max(0,int(math.floor(4*y/512))));cells.append(cx+4*cy);(fit if (cx+cy)%2==0 else check).append(i)
    assert fit==fi.tolist() and check==ci.tolist() and cells==b['source_cells'].tolist();valid=m.shape==(2,3) and all(math.isfinite(v) for rr in m for v in rr);residual=[]
    for (x,y),(u,v) in zip(a,targetpts):residual.append(math.hypot(m[0,0]*x+m[0,1]*y+m[0,2]-u,m[1,0]*x+m[1,1]*y+m[1,2]-v) if valid else math.inf)
    actual=np.load(r/'all_pair_residuals.npy',allow_pickle=False);assert len(actual)==len(residual)
    for v,w in zip(actual,residual):assert v==w if not math.isfinite(w) else abs(v-w)<=1e-10;comparisons+=1
    nfit=int(sum(b['fit_inliers'].tolist()));fc=len(set(cells[i] for i,good in zip(fi,b['fit_inliers']) if good));cc=len(set(cells[i] for i in ci));cv=[residual[i] for i in ci];med=quantile(cv,.5) if valid and cv else None;q95=quantile(cv,.95) if valid and cv else None;maximum=max(cv) if valid and cv else None;det=m[0,0]*m[1,1]-m[0,1]*m[1,0] if valid else None
    gates=dict(finite_matrix=valid,positive_plausible_determinant=bool(valid and .01<det<100),at_least30_fit_inliers=nfit>=30,at_least20_check_pairs=len(ci)>=20,at_least6_fit_inlier_cells=fc>=6,at_least6_check_cells=cc>=6,check_median_at_most2=med is not None and med<=2,check_p95_at_most5=q95 is not None and q95<=5);assert gates==row['gates'];assert row['status']==('ACCEPT_FIXED_AFFINE' if all(gates.values()) else 'REFUSE_FIXED_AFFINE');assert row['fit_pairs']==len(fi) and row['fit_inliers']==nfit and row['check_pairs']==len(ci) and row['fit_inlier_cells']==fc and row['check_cells']==cc;close(med,row['check_median_pixels']);close(q95,row['check_p95_pixels']);close(maximum,row['check_max_pixels']);close(det,row['determinant']);trutherror=None
    if row['known_matrix'] is not None and valid:
        truth=row['known_matrix'];errors=[]
        for y in [0,255.5,511]:
            for x in [0,255.5,511]:errors.append(math.hypot((m[0,0]-truth[0][0])*x+(m[0,1]-truth[0][1])*y+m[0,2]-truth[0][2],(m[1,0]-truth[1][0])*x+(m[1,1]-truth[1][1])*y+m[1,2]-truth[1][2]))
        trutherror=max(errors)
    close(trutherror,row['true_probe_max_error_pixels']);met=all(gates.values()) and trutherror is not None and trutherror<=2 if row['positive'] else not all(gates.values());assert met==row['registered_prediction_met'];out.append(dict(case=name,status=row['status'],prediction_met=met))
s=load(o/'summary.json');assert s['cases']==6 and s['joint_registered_control_readiness']==all(r['prediction_met'] for r in out);assert s['P1']=='PASS_12_FIXTURES';guard=load('logs/storage_resume_2026_10_03/E563_UNSIGNED_OPTICAL_SYNTHETIC_CONTROLS_guard.json');assert guard['worker_returncode']==0 and not guard['stop_reason'] and not guard['storage_events'];verify_bindings(f['bindings']);dump(o/'independent_registration_audit.json',dict(status='pass',K4='PASS_EXACT_REPLAY_AND_INDEPENDENT_SCALAR_CHECKS',array_replays=replays,scalar_residual_comparisons=comparisons,scalar_tolerance=1e-10,controls=out,joint_registered_control_readiness=s['joint_registered_control_readiness'],shared_OpenCV_feature_match_and_RANSAC_replay_explicit=True,scalar_geometry_and_quantile_audit_independent=True,source_free_only=True,physical_native_registration_or_glyph_truth_not_qualified=True));print(load(o/'independent_registration_audit.json'))
