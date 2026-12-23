"""Fixed odd-cell pixel evidence. Scores are not probabilities or readings."""
import math
import numpy as np
from src.imaging.affine_frame_registration import apply

PATCH=32
STRIDE=16
MIN_SUPPORT=512

def select_patches(source,support):
    if source.dtype!=np.uint8 or source.ndim!=2 or support.dtype!=bool or support.shape!=source.shape:raise ValueError('uint8 source and equal Boolean support required')
    h,w=source.shape;centers=[];cellids=[];weights=[];values=[]
    for cy in range(16,h-15,STRIDE):
        for cx in range(16,w-15,STRIDE):
            gx,gy=math.floor(4*cx/w),math.floor(4*cy/h)
            if (gx+gy)%2!=1:continue
            if any(math.floor(4*x/w)!=gx for x in [cx-16,cx+15]) or any(math.floor(4*y/h)!=gy for y in [cy-16,cy+15]):continue
            mask=support[cy-16:cy+16,cx-16:cx+16]
            if int(mask.sum())<MIN_SUPPORT:continue
            centers.append([cx,cy]);cellids.append(gx+4*gy);weights.append(mask.ravel());values.append(source[cy-16:cy+16,cx-16:cx+16].ravel())
    return dict(centers=np.asarray(centers,dtype=np.int64).reshape(-1,2),cellids=np.asarray(cellids,dtype=np.int64),weights=np.asarray(weights,dtype=bool).reshape(-1,1024),reference_samples=np.asarray(values,dtype=np.uint8).reshape(-1,1024))

def patch_points(centers):
    y,x=np.indices((32,32));offset=np.column_stack([x.ravel()-16,y.ravel()-16])
    return centers[:,None,:]+offset[None,:,:]

def bilinear(image,points):
    if image.dtype!=np.uint8 or image.ndim!=2:raise ValueError('uint8 gray target required')
    p=np.asarray(points,dtype=np.float64)
    if p.ndim!=2 or p.shape[1]!=2 or not np.isfinite(p).all():raise ValueError('Finite point pairs required')
    h,w=image.shape;x=p[:,0];y=p[:,1];valid=(x>=0)&(y>=0)&(x<=w-1)&(y<=h-1);xx=np.clip(x,0,w-1);yy=np.clip(y,0,h-1);x0=np.floor(xx).astype(np.int64);y0=np.floor(yy).astype(np.int64);x1=np.minimum(x0+1,w-1);y1=np.minimum(y0+1,h-1);fx=xx-x0;fy=yy-y0
    sampled=(1-fx)*(1-fy)*image[y0,x0]+fx*(1-fy)*image[y0,x1]+(1-fx)*fy*image[y1,x0]+fx*fy*image[y1,x1];sampled[~valid]=0
    return sampled,valid

def correlations(reference,target,weights,valid):
    if reference.shape!=target.shape or weights.shape!=reference.shape or valid.shape!=reference.shape or weights.dtype!=bool or valid.dtype!=bool:raise ValueError('Equal patch/sample arrays and Boolean masks required')
    counts=weights.sum(axis=1);safe=np.maximum(counts,1);a=np.asarray(reference,dtype=float);b=np.asarray(target,dtype=float);am=(a*weights).sum(axis=1)/safe;bm=(b*weights).sum(axis=1)/safe;ac=(a-am[:,None])*weights;bc=(b-bm[:,None])*weights;av=(ac*ac).sum(axis=1);bv=(bc*bc).sum(axis=1);defined=(counts>0)&np.all(valid|~weights,axis=1)&(av>1e-12)&(bv>1e-12);scores=np.full(len(counts),-1.,dtype=float);scores[defined]=np.clip((ac*bc).sum(axis=1)[defined]/np.sqrt(av[defined]*bv[defined]),-1,1)
    return scores,defined

def pose_scores(selection,target,matrix):
    points=patch_points(selection['centers']);mapped=apply(matrix,points.reshape(-1,2));sampled,valid=bilinear(target,mapped);shape=selection['reference_samples'].shape;sampled=sampled.reshape(shape);valid=valid.reshape(shape);scores,defined=correlations(selection['reference_samples'],sampled,selection['weights'],valid)
    cells=sorted(set(selection['cellids'].tolist()));medians={str(c):float(np.median(scores[selection['cellids']==c])) for c in cells}
    return dict(target_samples=sampled,target_valid=valid,patch_scores=scores,patch_defined=defined),dict(cells=medians,median_cell_score=float(np.median(list(medians.values()))) if cells else None,defined_fraction=float(defined.mean()) if len(defined) else 0,undefined_patch_score=-1,all_selected_patches_retained=True)

def assess(selection,candidate,wrong):
    cells=sorted(set(selection['cellids'].tolist()));gap=float(np.median([candidate['cells'][str(c)]-wrong['cells'][str(c)] for c in cells])) if cells else None
    gates=dict(at_least20_fixed_patches=len(selection['centers'])>=20,at_least6_odd_cells=len(cells)>=6,candidate_defined_fraction_at_least90pct=candidate['defined_fraction']>=.9,wrong_defined_fraction_at_least90pct=wrong['defined_fraction']>=.9,candidate_median_cell_score_at_least60pct=candidate['median_cell_score'] is not None and candidate['median_cell_score']>=.6,median_paired_cell_gap_at_least30pct=gap is not None and gap>=.3)
    return dict(status='ACCEPT_PIXEL_AGREEMENT' if all(gates.values()) else 'REFUSE_PIXEL_AGREEMENT',gates=gates,fixed_patches=len(selection['centers']),odd_cells=len(cells),median_paired_cell_gap=gap,correlation_not_probability=True,overlapping_patches_not_independent_samples=True)
