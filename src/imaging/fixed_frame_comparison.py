"""Fixed zero-origin photographic diagnostics; no fit, resampling or registration."""
import numpy as np


def luma(array):
    a=np.asarray(array)
    if a.dtype!=np.uint8:raise ValueError('Exact8bit decoded pixels required')
    if a.ndim==2:return a.astype(np.float64)
    if a.ndim==3 and a.shape[2]==3:return (77*a[:,:,0].astype(np.uint32)+150*a[:,:,1].astype(np.uint32)+29*a[:,:,2].astype(np.uint32)).astype(np.float64)/256
    raise ValueError('L or RGB arrays required')


def compare(left,right,stride=8,offset=8):
    a,b=luma(left),luma(right)
    if a.shape!=b.shape or min(a.shape)<=2*offset or type(stride) is not int or stride<1 or type(offset) is not int or offset<1:raise ValueError('Matching sufficiently large frames and exactpositive sampling required')
    ys=np.arange(offset,a.shape[0]-offset,stride);xs=np.arange(offset,a.shape[1]-offset,stride);reference=a[np.ix_(ys,xs)].ravel();candidates=[('ZERO',b,0,0),('MIRROR_X',b[:,::-1],0,0),('MIRROR_Y',b[::-1,:],0,0),('ROTATE_180',b[::-1,::-1],0,0),('SHIFT_X_PLUS',b,offset,0),('SHIFT_X_MINUS',b,-offset,0),('SHIFT_Y_PLUS',b,0,offset),('SHIFT_Y_MINUS',b,0,-offset)];rows=[]
    for name,image,dx,dy in candidates:
        other=image[np.ix_(ys+dy,xs+dx)].ravel();x=reference-reference.mean();y=other-other.mean();denom=float(np.sqrt(np.dot(x,x)*np.dot(y,y)));r=float(np.dot(x,y)/denom) if denom else None;rows.append(dict(candidate=name,correlation=r,mean_absolute_difference=float(np.abs(reference-other).mean()),sampled_pixels=len(other)))
    zero=rows[0]['correlation'];alternates=[r['correlation'] for r in rows[1:] if r['correlation'] is not None];margin=zero-max(alternates) if zero is not None and len(alternates)==7 else None
    return dict(exact_same_mode_and_pixels=(np.asarray(left).shape==np.asarray(right).shape and np.array_equal(left,right)),rows=rows,zero_margin=margin,limited_spatial_diagnostic=(zero is not None and zero>=.98 and margin is not None and margin>=.02),stride=stride,offset=offset,no_transform_fitted_or_applied_to_source=True,not_folio_or_semantic_proof=True)
