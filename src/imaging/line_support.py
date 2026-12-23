"""Deterministic ink-support segmentation; supports are not character labels."""
import numpy as np
from PIL import Image

def validate_box(box,size):
    if len(box)!=4 or any(type(x) is not int for x in box): raise ValueError('four integer half-open coordinates required')
    x0,y0,x1,y1=box;w,h=size
    if not (0<=x0<x1<=w and 0<=y0<y1<=h): raise ValueError('box outside source or empty')
    return tuple(box)

def crop_exact(image,box):
    return image.crop(validate_box(box,image.size))

def otsu_foreground(image):
    gray=np.asarray(image.convert('L'),dtype=np.uint8)
    if gray.ndim!=2 or gray.size==0: raise ValueError('nonempty 2D grayscale image required')
    hist=np.bincount(gray.ravel(),minlength=256).astype(np.float64)
    occupied=np.flatnonzero(hist)
    if len(occupied)==1:
        return np.zeros(gray.shape,dtype=bool),int(occupied[0]),True
    weights=np.cumsum(hist);sums=np.cumsum(hist*np.arange(256));n=hist.sum()
    denominator=weights*(n-weights);valid=denominator>0
    score=np.full(256,-np.inf);score[valid]=(sums[-1]*weights[valid]-sums[valid]*n)**2/denominator[valid]
    threshold=int(np.argmax(score)) # deterministic lowest threshold in ties
    return gray<=threshold,threshold,False

def true_runs(values):
    v=np.asarray(values)
    if v.ndim!=1 or v.dtype!=np.bool_: raise ValueError('one-dimensional boolean vector required')
    edges=np.diff(np.r_[False,v,False].astype(np.int8));return [(int(a),int(b)) for a,b in zip(np.flatnonzero(edges==1),np.flatnonzero(edges==-1))]

def segment_columns(foreground,min_pixels=2,min_gap=12):
    f=np.asarray(foreground)
    if f.ndim!=2 or f.dtype!=np.bool_ or min_pixels<1 or min_gap<1:raise ValueError('boolean mask and positive thresholds required')
    counts=f.sum(axis=0,dtype=np.int64);active=counts>=min_pixels;occupied=np.flatnonzero(active)
    if not len(occupied):return dict(column_counts=counts.tolist(),active=active.tolist(),separators=[],segments=[])
    lo=int(occupied[0]);hi=int(occupied[-1])+1
    gaps=[(a+lo,b+lo) for a,b in true_runs(~active[lo:hi]) if b-a>=min_gap]
    segments=[];start=lo
    for a,b in gaps:
        if start<a:segments.append((start,a))
        start=b
    if start<hi:segments.append((start,hi))
    return dict(column_counts=counts.tolist(),active=active.tolist(),separators=[list(x) for x in gaps],segments=[list(x) for x in segments])

def source_intervals(local_intervals,box):
    x0,y0,x1,y1=box
    if any(not (0<=a<b<=x1-x0) for a,b in local_intervals):raise ValueError('local interval outside crop')
    return [[x0+a,y0,x0+b,y1] for a,b in local_intervals]