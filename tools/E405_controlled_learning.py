import numpy as np
def minimum(target):return len(target)+sum(a==b for a,b in zip(target,target[1:]))
def rotation_donors(targets,times):
    n=len(targets)
    if n<2 or len(times)!=n:return None
    for offset in range(1,n):
        donors=[(i+offset)%n for i in range(n)]
        if all(targets[i]!=targets[j] and times[i]>=minimum(targets[j]) for i,j in enumerate(donors)):return dict(offset=offset,donors=donors)
    return None
def pixels(view):
    if view.dtype!=np.uint8 or view.ndim!=2 or view.shape[0]!=32:raise ValueError('Frozen full32-height view required')
    return (1-view.astype(np.float32)/255)[None,None,:,:]
def median_constant(view):return float(np.float32(1-float(np.median(view))/255))
