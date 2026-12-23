import numpy as np
def geometry(width,height):
    if any(type(v) is not int or v<1 for v in [width,height]):raise ValueError('Positive integer source dimensions required')
    ideal=round(width*64/height);view_width=max(2,min(2048,ideal));return dict(view_size=[view_width,64],T=view_width//2,width_cap_compression=ideal>2048)
def pixels64(view):
    if not isinstance(view,np.ndarray) or view.dtype!=np.uint8 or view.ndim!=2 or view.shape[0]!=64 or not 2<=view.shape[1]<=2048:raise ValueError('Frozen full64-height view required')
    return (1-view.astype(np.float32)/255)[None,None,:,:]
