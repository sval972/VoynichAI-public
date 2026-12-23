"""Fixed source-free processed-reference worlds, no native source values."""
import numpy as np
from tools.E441_synthetic_frames import texture
from tools.E446_partial_frames import warp768
from src.imaging.documented_uv_style import plate,jpeg85

def masked(a):
    y,x=np.indices((512,512));r2=(x-255.5)**2+(y-255.5)**2
    return np.where((r2>=165**2)&(r2<=235**2),a,0).astype(np.uint8)

def cases():
    a=texture(448001,768);b=texture(448002,768)
    pa=plate(a);pb=plate(b);m=np.array([[1.03,.04,-15],[-.03,.96,20]],dtype=float)
    source1=jpeg85(masked(pa[96:608,128:640]))[0];source2=jpeg85(masked(pb[100:612,140:652]))[0]
    periodic=np.tile(texture(448004,64),(12,12));pp=plate(periodic)
    return [('positive_processed1',source1,a,np.array([[1.,0,128],[0,1.,96]]),True),
        ('positive_processed2',source2,warp768(b,m),np.array([[1.03,.04,133.2],[-.03,.96,111.8]]),True),
        ('negative_blank',np.full((512,512),18,dtype=np.uint8),np.full((768,768),128,dtype=np.uint8),None,False),
        ('negative_unrelated',source1,texture(448003,768),None,False),
        ('negative_repeating',jpeg85(masked(pp[96:608,128:640]))[0],periodic,None,False)]
