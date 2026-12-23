from pathlib import Path
import sys,math,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np,cv2
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.imaging.eligible_affine_registration import prepare_pair
from tools.E453_mask_audit import audit_masks
from tools.E456_chain_audit import audit_chain
p=load('data/metadata/E456_preregistration.json');f=load('data/metadata/E456_completed_outputs_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);o=Path('results/E456/v1');assert not (o/'independent_frame_registration_audit.json').exists();runtime=load('data/metadata/E441_OpenCV_runtime_v1.json');assert cv2.__version__==runtime['version']
for r in runtime['native_extensions']:assert hashlib.sha256(Path(r['path']).read_bytes()).hexdigest()==r['sha256']
frames=load(o/'working_frames.json');arrays=[]
for frame,key in zip(frames,['source','target']):
    spec=p[key];assert frame['source_path']==spec['path'] and frame['source_sha256']==sha(spec['path'])
    with Image.open(spec['path']) as im:
        im.load();assert im.mode=='RGB' and list(im.size)==spec['size'];assert hashlib.sha256(im.tobytes()).hexdigest()==frame['decoded_RGB_pixel_bytes_sha256'];region=im if key=='source' else im.crop(p['target_context']['box']);w,h=region.size;L=max(w,h);ww=max(1,w*1536//L) if L>1536 else w;wh=max(1,h*1536//L) if L>1536 else h;gray=region.convert('L');expected=np.asarray(gray.resize((ww,wh),Image.Resampling.LANCZOS) if (ww,wh)!=(w,h) else gray).copy()
    assert frame['working_size']==[ww,wh] and sha(frame['working_path'])==frame['working_sha256']
    with Image.open(frame['working_path']) as im:assert im.mode=='L';working=np.asarray(im).copy()
    assert np.array_equal(expected,working);arrays.append(working);sx,sy=ww/w,wh/h;assert np.allclose(frame['pixel_center_transform'],[[sx,0,(sx-1)/2],[0,sy,(sy-1)/2],[0,0,1]],rtol=0,atol=1e-15)
assert frames[0]['working_size']==[1536,1515] and frames[1]['original_size']==p['target_context']['size'];assert frames[1]['decoded_RGB_pixel_bytes_sha256']==load('results/E454/v1/reference_binding.json')['pixel_bytes_sha256'];chain_audit=audit_chain(p);mask_audit=audit_masks(p,frames,o);source_mask=np.load(o/'source_mask.npy',allow_pickle=False);target_mask=np.load(o/'target_mask.npy',allow_pickle=False);replay=prepare_pair(*arrays,source_mask,target_mask)
with np.load(o/'fitted_candidate.npz',allow_pickle=False) as data:b={k:data[k].copy() for k in data.files}
assert set(b)==set(replay)
for role,eligibility in [('source',source_mask),('target',target_mask)]:
    records=b[role+'_all_candidate_records'];eligible=[]
    for i,candidate_record in enumerate(records):
        x,y=candidate_record[:2];ix=math.floor(x+.5);iy=math.floor(y+.5)
        if 0<=ix<eligibility.shape[1] and 0<=iy<eligibility.shape[0] and eligibility[iy,ix]:eligible.append(i)
    expected=sorted(eligible,key=lambda i:(-records[i,4],records[i,5],records[i,0],records[i,1],records[i,2],records[i,3],records[i,6],i))[:3000]
    assert expected==b[role+'_selected_candidate_indices'].tolist()
    assert np.array_equal(records[expected,:2],b[role+'_points'])

for key in b:assert np.array_equal(b[key],replay[key]),key
fitted=load(o/'fit_before_checks.json');assert sha(fitted['candidate_path'])==fitted['sha256'] and fitted['geometric_check_and_secondary_metrics_not_yet_evaluated'];a=b['matched_source'];target=b['matched_target'];m=b['matrix'];fi=b['fit_indices'];ci=b['check_indices'];cell=[];fit=[];check=[];sw,sh=frames[0]['working_size']
for i,(x,y) in enumerate(a):
    cx=min(3,max(0,math.floor(4*x/sw)));cy=min(3,max(0,math.floor(4*y/sh)));cell.append(cx+4*cy);(fit if (cx+cy)%2==0 else check).append(i)
assert fit==fi.tolist() and check==ci.tolist() and cell==b['source_cells'].tolist();assert len(b['match_indices'])==len(a) and all(int(row[0])<int(nextrow[0]) for row,nextrow in zip(b['match_indices'],b['match_indices'][1:]));valid=m.shape==(2,3) and all(math.isfinite(v) for r in m for v in r)
def scalar_errors(matrix,dest):
    return [math.hypot(matrix[0][0]*x+matrix[0][1]*y+matrix[0][2]-u,matrix[1][0]*x+matrix[1][1]*y+matrix[1][2]-v) for (x,y),(u,v) in zip(a,dest)]
def q(values,t):
    if not values:return None
    v=sorted(values);pos=(len(v)-1)*t;lo=math.floor(pos);hi=math.ceil(pos);return v[lo]+(v[hi]-v[lo])*(pos-lo)
def equal(x,y):
    assert (x is None)==(y is None)
    if x is not None:assert abs(x-y)<=1e-10
res=scalar_errors(m,target) if valid else [math.inf]*len(a);stored=np.load(o/'all_pair_residuals.npy',allow_pickle=False);assert len(stored)==len(res)
for x,y in zip(res,stored):assert x==y if not math.isfinite(x) else abs(x-y)<=1e-10
nfit=sum(int(v) for v in b['fit_inliers']);fc=len(set(cell[i] for i,v in zip(fi,b['fit_inliers']) if v));cc=len(set(cell[i] for i in ci));cr=[res[i] for i in ci];med=q(cr,.5) if valid else None;p95=q(cr,.95) if valid else None;mx=max(cr) if valid and cr else None;det=m[0,0]*m[1,1]-m[0,1]*m[1,0] if valid else None;gates=dict(finite_matrix=valid,positive_plausible_determinant=bool(valid and .01<det<100),at_least30_fit_inliers=nfit>=30,at_least20_check_pairs=len(ci)>=20,at_least6_fit_inlier_cells=fc>=6,at_least6_check_cells=cc>=6,check_median_at_most2=med is not None and med<=2,check_p95_at_most5=p95 is not None and p95<=5);row=load(o/'metrics.json');assert gates==row['gates'] and row['status']==('ACCEPT_FIXED_AFFINE' if all(gates.values()) else 'REFUSE_FIXED_AFFINE');assert row['fit_inliers']==nfit and row['fit_pairs']==len(fi) and row['check_pairs']==len(ci) and row['fit_inlier_cells']==fc and row['check_cells']==cc;equal(med,row['check_median_pixels']);equal(p95,row['check_p95_pixels']);equal(mx,row['check_max_pixels']);equal(det,row['determinant']);comp=row['comparison'];gap=None;matrix=load(o/'original_frame_candidate.json')
if valid:
    so=frames[0]['original_size'];to=frames[1]['original_size'];tw,th=frames[1]['working_size'];sx,sy=sw/so[0],sh/so[1];tx,ty=tw/to[0],th/to[1];original=[[m[0,0]*sx/tx,m[0,1]*sy/tx,(m[0,0]*(sx-1)/2+m[0,1]*(sy-1)/2+m[0,2]-(tx-1)/2)/tx],[m[1,0]*sx/ty,m[1,1]*sy/ty,(m[1,0]*(sx-1)/2+m[1,1]*(sy-1)/2+m[1,2]-(ty-1)/2)/ty]];original[0][2]+=p['target_context']['box'][0];original[1][2]+=p['target_context']['box'][1];assert np.allclose(matrix['original_source_to_target_affine_matrix'],original,rtol=0,atol=1e-10) and np.array_equal(matrix['working_affine_matrix'],m)
    bx,by=tw/sw,th/sh;baseres=scalar_errors([[bx,0,(bx-1)/2],[0,by,(by-1)/2]],target);assert np.allclose(np.load(o/'dimension_baseline_pair_residuals.npy'),baseres,rtol=0,atol=1e-10)
    if len(a)>=2:
        wrong=[target[(i+1)%len(a)] for i in range(len(a))];wr=scalar_errors(m,wrong);assert np.allclose(np.load(o/'cyclic_mismatch_pair_residuals.npy'),wr,rtol=0,atol=1e-10)
        if len(ci):
            wrongcheck=[wr[i] for i in ci];basecheck=[baseres[i] for i in ci];gap=q(wrongcheck,.5)-med;assert comp['status']=='EVALUATED';equal(comp['mismatch_check_median_pixels'],q(wrongcheck,.5));equal(comp['mismatch_check_p95_pixels'],q(wrongcheck,.95));equal(comp['paired_median_gap_pixels'],gap);equal(comp['dimension_baseline_check_median_pixels'],q(basecheck,.5));equal(comp['dimension_baseline_check_p95_pixels'],q(basecheck,.95))
else:assert matrix['original_source_to_target_affine_matrix'] is None
accepted=all(gates.values()) and gap is not None and gap>=20;assert row['registered_prediction_met']==accepted and row['N2']==('PASS_FIXED_GEOMETRY_AND_PAIR_GAP' if accepted else 'FAIL_OR_UNKNOWN');assert matrix['candidate_geometry_accepted']==accepted;summary=load(o/'summary.json');assert summary['candidate_geometry_accepted']==accepted;assert load(o/'exposure_log.json')['manual_views']==0;assert 'Ran 27 tests' in (o/'fixtures.stderr.txt').read_text(encoding='utf8');assert load('data/metadata/folio_split.json')['f85_f86']['split']=='train';g=load('logs/storage_resume_2026_10_03/E456_PROCESSED_CROP_FRAME_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'];verify_bindings(f['bindings']);dump(o/'independent_frame_registration_audit.json',dict(status='pass',chain_audit=chain_audit,mask_audit=mask_audit,N1=summary['N1'],N2=row['N2'],N3='PASS_EXACT_ARRAY_PIXEL_REPLAY_AND_SCALAR_GEOMETRY',array_replays=len(b),scalar_pair_residuals=len(res),scalar_tolerance=1e-10,candidate_geometry_accepted=accepted,paired_check_median=med,paired_check_p95=p95,cyclic_mismatch_median_gap=gap,shared_Pillow_kernel_and_OpenCV_estimator_replay_explicit=True,no_annotation_transfer_manual_views_or_glyph_truth=True));print(load(o/'independent_frame_registration_audit.json'))
