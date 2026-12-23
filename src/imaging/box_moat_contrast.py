"""Fixed geometric darkness contrast, not an ink/character classifier."""
import numpy as np
from src.imaging.exact_tiff_crop import validate_box

def luma(rgb):
    a=np.asarray(rgb)
    if a.dtype!=np.uint8 or a.ndim!=3 or a.shape[2]!=3 or min(a.shape[:2])<1:raise ValueError('Nonempty uint8 RGB required')
    return (a[:,:,0].astype(np.int32)*77+a[:,:,1].astype(np.int32)*150+a[:,:,2].astype(np.int32)*29)

def routes(box,width,height):
    x0,y0,x1,y1=validate_box(box,width,height)
    return dict(H_MINUS_Y=[x0,y0,x1,y1],UNFLIPPED_Y=[x0,height-y1,x1,height-y0],MIRROR_X=[width-x1,y0,width-x0,y1],MIRROR_X_UNFLIPPED_Y=[width-x1,height-y1,width-x0,height-y0])

def measure(lum,box):
    a=np.asarray(lum)
    if a.ndim!=2 or not np.issubdtype(a.dtype,np.integer):raise ValueError('Integer luma plane required')
    height,width=a.shape;x0,y0,x1,y1=validate_box(box,width,height);w,h=x1-x0,y1-y0
    outer=validate_box([x0-w,y0-h,x1+w,y1+h],width,height)
    core_sum=int(a[y0:y1,x0:x1].sum(dtype=np.int64));outer_sum=int(a[outer[1]:outer[3],outer[0]:outer[2]].sum(dtype=np.int64));core_n=w*h;moat_n=8*core_n
    # Positive means core darker than its surrounding 3x3-box moat. 256 luma units per gray level.
    return dict(core_box=list(box),outer_box=list(outer),core_sum=core_sum,moat_sum=outer_sum-core_sum,core_pixels=core_n,moat_pixels=moat_n,moat_minus_core_gray=((outer_sum-core_sum)/moat_n-core_sum/core_n)/256)
