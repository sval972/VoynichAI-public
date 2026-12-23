"""Source-free partial-frame controls; fixed inversion, no native image values."""
import numpy as np
from PIL import Image
from tools.E441_synthetic_frames import texture

def annular_reference(crop):
    if crop.dtype!=np.uint8 or crop.shape!=(512,512):raise ValueError('512-square uint8 crop required')
    y,x=np.indices(crop.shape);r2=(x-255.5)**2+(y-255.5)**2
    mask=(r2>=165**2)&(r2<=235**2)
    return np.where(mask,255-crop,0).astype(np.uint8)

def invert_reference(raw):
    if raw.dtype!=np.uint8 or raw.ndim!=2:raise ValueError('uint8 grayscale required')
    return 255-raw

def warp768(source,matrix):
    a,b,tx=matrix[0];c,d,ty=matrix[1];det=a*d-b*c
    tx=tx+.5-.5*(a+b);ty=ty+.5-.5*(c+d)
    coeff=(d/det,-b/det,(b*ty-d*tx)/det,-c/det,a/det,(c*tx-a*ty)/det)
    return np.asarray(Image.fromarray(source).transform((768,768),Image.Transform.AFFINE,coeff,resample=Image.Resampling.BILINEAR,fillcolor=128)).copy()

def cases():
    a=texture(446001,768);b=texture(446002,768)
    raw1=annular_reference(a[96:608,128:640]);raw2=annular_reference(b[100:612,140:652])
    m=np.array([[1.03,.04,-15],[-.03,.96,20]],dtype=float)
    tile=texture(446004,64);periodic=np.tile(tile,(12,12))
    return [('positive_partial1',raw1,a,np.array([[1.,0,128],[0,1.,96]]),True),
        ('positive_partial2',raw2,warp768(b,m),np.array([[1.03,.04,133.2],[-.03,.96,111.8]]),True),
        ('negative_blank',np.zeros((512,512),dtype=np.uint8),np.full((768,768),128,dtype=np.uint8),None,False),
        ('negative_unrelated',raw1,texture(446003,768),None,False),
        ('negative_repeating',annular_reference(periodic[96:608,128:640]),periodic,None,False)]
