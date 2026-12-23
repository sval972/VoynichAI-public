"""Fixed source-only ROI patches; exploratory locality, never physical units."""
import numpy as np

def select_context(source,support,box):
    if source.dtype!=np.uint8 or source.ndim!=2 or support.dtype!=bool or support.shape!=source.shape:raise ValueError('uint8 source/equal Boolean support required')
    if len(box)!=4 or any(type(v) is not int for v in box):raise ValueError('Integer ROI required')
    x0,y0,x1,y1=box;h,w=source.shape
    if not(0<=x0<x1<=w and 0<=y0<y1<=h):raise ValueError('Contained nonempty ROI required')
    centers=[];weights=[];samples=[]
    for y in range(16,h-15,16):
        for x in range(16,w-15,16):
            if not(x0<=x-16 and x+16<=x1 and y0<=y-16 and y+16<=y1):continue
            mask=support[y-16:y+16,x-16:x+16]
            if int(mask.sum())<512:continue
            centers.append([x,y]);weights.append(mask.ravel());samples.append(source[y-16:y+16,x-16:x+16].ravel())
    return dict(centers=np.asarray(centers,dtype=np.int64).reshape(-1,2),cellids=np.zeros(len(centers),dtype=np.int64),weights=np.asarray(weights,dtype=bool).reshape(-1,1024),reference_samples=np.asarray(samples,dtype=np.uint8).reshape(-1,1024))

def assess_context(selection,candidate_arrays,wrong_arrays):
    n=len(selection['centers']);a=candidate_arrays;b=wrong_arrays
    score=float(np.median(a['patch_scores'])) if n else None;wrong=float(np.median(b['patch_scores'])) if n else None;gap=float(np.median(a['patch_scores']-b['patch_scores'])) if n else None;af=float(a['patch_defined'].mean()) if n else 0.;bf=float(b['patch_defined'].mean()) if n else 0.
    gates=dict(at_least2_patches=n>=2,candidate_defined90=af>=.9,wrong_defined90=bf>=.9,candidate_score60=score is not None and score>=.6,paired_gap30=gap is not None and gap>=.3)
    return dict(status='SUPPORTED_LOCAL_IMAGE_AGREEMENT' if all(gates.values()) else ('UNKNOWN_SPARSE' if n<2 else 'REFUSE_LOCAL_IMAGE_AGREEMENT'),gates=gates,patches=n,candidate_score=score,wrong_score=wrong,paired_gap=gap,candidate_defined_fraction=af,wrong_defined_fraction=bf,all_patches_retained=True,overlapping_dependent_not_confidence=True)
