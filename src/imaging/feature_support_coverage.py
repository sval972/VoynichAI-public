"""Sample explicit reference support; nominal coordinates are not physical truth."""
import numpy as np

def support(gray,threshold=16):
    if gray.dtype!=np.uint8 or gray.ndim!=2 or type(threshold) is not int or not 0<=threshold<=255:raise ValueError('uint8 image and integer threshold required')
    return gray>threshold

def membership(points,mask):
    p=np.asarray(points,dtype=float)
    if p.ndim!=2 or p.shape[1]!=2 or not np.isfinite(p).all() or mask.dtype!=bool or mask.ndim!=2:raise ValueError('Finite points and Boolean support required')
    q=np.floor(p+.5).astype(np.int64);x,y=q[:,0],q[:,1];valid=(x>=0)&(y>=0)&(x<mask.shape[1])&(y<mask.shape[0]);out=np.zeros(len(p),dtype=bool);out[valid]=mask[y[valid],x[valid]]
    return out,valid

def original_points(points,original_size,working_size,origin=(0,0)):
    p=np.asarray(points,dtype=float);ow,oh=original_size;ww,wh=working_size
    if min(ow,oh,ww,wh)<=0 or p.ndim!=2 or p.shape[1]!=2 or not np.isfinite(p).all():raise ValueError('Positive sizes and finite pairs required')
    return (p+.5)*np.asarray([ow/ww,oh/wh])-.5+np.asarray(origin)
