"""Dark-run measurements and CONDITIONAL exclusion of edge-connected exact zero.

Excluded pixels are not certified background. Legitimate boundary ink can be lost.
"""
import numpy as np
import cv2


def exact_zero_edge_component(rgb):
    a=np.asarray(rgb)
    if a.dtype!=np.uint8 or a.ndim!=3 or a.shape[2]!=3 or not a.shape[0] or not a.shape[1]:raise ValueError('Nonempty uint8 RGB raster required')
    zero=np.all(a==0,axis=2).astype(np.uint8)
    count,labels=cv2.connectedComponents(zero,connectivity=4)
    edge=np.unique(np.concatenate([labels[0],labels[-1],labels[:,0],labels[:,-1]]));edge=edge[edge!=0]
    flag=np.zeros(count,dtype=np.bool_);flag[edge]=True
    return flag[labels]


def longest_horizontal_run(mask):
    a=np.asarray(mask)
    if a.ndim!=2 or a.dtype!=np.bool_ or not a.shape[0] or not a.shape[1]:raise ValueError('Nonempty boolean plane required')
    padded=np.pad(a,((0,0),(1,1)),constant_values=False).astype(np.int8)
    delta=np.diff(padded,axis=1);ys,starts=np.nonzero(delta==1);ye,ends=np.nonzero(delta==-1);assert np.array_equal(ys,ye)
    if not len(starts):return dict(length=0,row=None,start=None,end_exclusive=None)
    lengths=ends-starts;i=int(np.argmax(lengths))
    return dict(length=int(lengths[i]),row=int(ys[i]),start=int(starts[i]),end_exclusive=int(ends[i]))


def diagnose(rgb, thresholds=(96,128,160,192)):
    a=np.asarray(rgb);excluded=exact_zero_edge_component(a)
    if any(type(t) is not int or not 0<=t<=255 for t in thresholds):raise ValueError('Literal integer thresholds required')
    lum=(a[:,:,0].astype(np.int32)*299+a[:,:,1].astype(np.int32)*587+a[:,:,2].astype(np.int32)*114)
    rows=[]
    for threshold in thresholds:
        dark=lum<=threshold*1000;raw=longest_horizontal_run(dark);conditional=longest_horizontal_run(dark & ~excluded)
        hit=int(excluded[raw['row'],raw['start']:raw['end_exclusive']].sum()) if raw['length'] else 0
        rows.append(dict(threshold=threshold,dark_pixels=int(dark.sum()),conditionally_retained_dark_pixels=int((dark & ~excluded).sum()),raw_longest_run=raw,conditional_longest_run=conditional,raw_longest_run_excluded_pixels=hit,conditional_run_reduction=raw['length']-conditional['length']))
    return dict(dimensions=[int(a.shape[1]),int(a.shape[0])],excluded_exact_zero_edge_pixels=int(excluded.sum()),threshold_rows=rows,exclusion_not_physical_background_truth=True),excluded
