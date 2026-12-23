import numpy as np
def quantize(rgb):
    a=np.asarray(rgb)
    if a.dtype!=np.float64 or a.ndim!=3 or a.shape[2]!=3 or not np.isfinite(a).all():
        raise ValueError('Finite float64 RGB context required')
    if np.any(a<0) or np.any(a>255):raise ValueError('No clipping of out-of-range values')
    return np.floor(a+0.5).astype(np.uint8)
