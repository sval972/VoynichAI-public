"""Fixed image geometry estimator; no script/letter or linguistic inference."""
import numpy as np
import cv2

PARAMETERS=dict(nfeatures=3000,nOctaveLayers=3,contrastThreshold=0.04,edgeThreshold=10,sigma=1.6)
RATIO=0.7
SEED=441731

def apply(matrix,points):
    a=np.asarray(matrix,dtype=np.float64);p=np.asarray(points,dtype=np.float64)
    if a.shape!=(2,3) or p.ndim!=2 or p.shape[1]!=2 or not np.isfinite(a).all() or not np.isfinite(p).all():raise ValueError('Finite affine matrix/point pairs required')
    return p@a[:,:2].T+a[:,2]

def cells(points,size):
    p=np.asarray(points,dtype=np.float64);w,h=size
    if w<=0 or h<=0 or p.ndim!=2 or p.shape[1]!=2 or not np.isfinite(p).all():raise ValueError('Invalid geometry partition input')
    x=np.clip(np.floor(4*p[:,0]/w).astype(np.int64),0,3);y=np.clip(np.floor(4*p[:,1]/h).astype(np.int64),0,3)
    return x+4*y,(x+y)%2==0

def resized_frame_matrix(original_size,working_size):
    ow,oh=original_size;ww,wh=working_size
    if min(ow,oh,ww,wh)<=0:raise ValueError('Positive frame sizes required')
    sx,sy=ww/ow,wh/oh
    return np.array([[sx,0,(sx-1)/2],[0,sy,(sy-1)/2],[0,0,1]],dtype=np.float64)

def original_frame_matrix(working_affine,source_original,source_working,target_original,target_working):
    a=np.vstack([np.asarray(working_affine,dtype=np.float64),[0,0,1]])
    if a.shape!=(3,3):raise ValueError('Working affine required')
    return (np.linalg.inv(resized_frame_matrix(target_original,target_working))@a@resized_frame_matrix(source_original,source_working))[:2]

def features(image):
    if image.dtype!=np.uint8 or image.ndim!=2 or min(image.shape)<=0:raise ValueError('Nonempty uint8 grayscale image required')
    cv2.setNumThreads(1);cv2.setRNGSeed(SEED)
    detector=cv2.SIFT_create(**PARAMETERS);keys,desc=detector.detectAndCompute(image,None)
    points=np.asarray([k.pt for k in keys],dtype=np.float64).reshape(-1,2)
    return points,np.zeros((0,128),dtype=np.float32) if desc is None else desc

def mutual_matches(a,b):
    if len(a)<2 or len(b)<2:return np.zeros((0,2),dtype=np.int64),np.zeros((0,4),dtype=np.float64)
    matcher=cv2.BFMatcher(cv2.NORM_L2,crossCheck=False);ab=matcher.knnMatch(a,b,k=2);ba=matcher.knnMatch(b,a,k=2)
    forward={pair[0].queryIdx:(pair[0],pair[1]) for pair in ab if len(pair)==2 and pair[0].distance<RATIO*pair[1].distance};reverse={pair[0].queryIdx:(pair[0],pair[1]) for pair in ba if len(pair)==2 and pair[0].distance<RATIO*pair[1].distance}
    rows=[];dist=[]
    for i,(m,n) in sorted(forward.items()):
        if m.trainIdx in reverse and reverse[m.trainIdx][0].trainIdx==i:
            r,s=reverse[m.trainIdx];rows.append([i,m.trainIdx]);dist.append([m.distance,n.distance,r.distance,s.distance])
    return np.asarray(rows,dtype=np.int64).reshape(-1,2),np.asarray(dist,dtype=np.float64).reshape(-1,4)

def prepare_pair(source,target):
    sp,sd=features(source);tp,td=features(target);idx,dist=mutual_matches(sd,td);a=sp[idx[:,0]];b=tp[idx[:,1]];cell,fitmask=cells(a,[source.shape[1],source.shape[0]]);fi=np.flatnonzero(fitmask);ci=np.flatnonzero(~fitmask);matrix=None;inliers=np.zeros(len(fi),dtype=np.uint8)
    if len(fi)>=3:
        cv2.setRNGSeed(SEED);matrix,mask=cv2.estimateAffine2D(a[fi],b[fi],method=cv2.RANSAC,ransacReprojThreshold=3,maxIters=2000,confidence=0.99,refineIters=10)
        if matrix is not None and mask is not None:inliers=mask.reshape(-1).astype(np.uint8)
    return dict(source_points=sp,source_descriptors=sd,target_points=tp,target_descriptors=td,match_indices=idx,match_distances=dist,matched_source=a,matched_target=b,source_cells=cell,fit_indices=fi,check_indices=ci,fit_inliers=inliers,matrix=np.zeros((0,3),dtype=np.float64) if matrix is None else matrix)

def evaluate(bundle):
    m=bundle['matrix'];a=bundle['matched_source'];b=bundle['matched_target'];fi=bundle['fit_indices'];ci=bundle['check_indices'];ins=bundle['fit_inliers'].astype(bool);cell=bundle['source_cells'];valid=m.shape==(2,3) and np.isfinite(m).all()
    residual=np.sqrt(np.sum((apply(m,a)-b)**2,axis=1)) if valid else np.full(len(a),np.inf);check=residual[ci];nfit=int(ins.sum());fitcells=len(set(cell[fi[ins]].tolist()));checkcells=len(set(cell[ci].tolist()));median=float(np.median(check)) if valid and len(check) else None;p95=float(np.quantile(check,.95)) if valid and len(check) else None;maximum=float(np.max(check)) if valid and len(check) else None;det=float(np.linalg.det(m[:,:2])) if valid else None
    gates=dict(finite_matrix=bool(valid),positive_plausible_determinant=bool(valid and .01<det<100),at_least30_fit_inliers=nfit>=30,at_least20_check_pairs=len(ci)>=20,at_least6_fit_inlier_cells=fitcells>=6,at_least6_check_cells=checkcells>=6,check_median_at_most2=median is not None and median<=2,check_p95_at_most5=p95 is not None and p95<=5)
    return dict(status='ACCEPT_FIXED_AFFINE' if all(gates.values()) else 'REFUSE_FIXED_AFFINE',gates=gates,source_keypoints=len(bundle['source_points']),target_keypoints=len(bundle['target_points']),mutual_ratio_matches=len(a),fit_pairs=len(fi),fit_inliers=nfit,check_pairs=len(ci),fit_inlier_cells=fitcells,check_cells=checkcells,check_median_pixels=median,check_p95_pixels=p95,check_max_pixels=maximum,determinant=det),residual
