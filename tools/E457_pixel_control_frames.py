"""Fixed processed-pixel worlds; shared worlds explicitly not independent data."""
import numpy as np
from PIL import Image
from tools.E441_synthetic_frames import texture
from tools.E446_partial_frames import warp768
from src.imaging.documented_uv_style import plate,jpeg85
from src.imaging.eligible_affine_registration import eroded_support

def reference(crop,mask,coarse=False):
    if coarse:crop=np.asarray(Image.fromarray(crop).resize((256,256),Image.Resampling.BOX).resize((512,512),Image.Resampling.NEAREST)).copy()
    value=np.clip(80+.65*crop,0,255).astype(np.uint8)
    return jpeg85(np.where(mask,value,0).astype(np.uint8))[0]

def cases():
    a=texture(457001,768);b=texture(457002,768);c=texture(457003,768);periodic=np.tile(texture(457004,64),(12,12));pa=plate(a);pb=plate(b);pp=plate(periodic);m=np.array([[1.03,.04,-15],[-.03,.96,20]],dtype=float);y,x=np.indices((512,512));r2=(x-255.5)**2+(y-255.5)**2;mask=(r2>=165**2)&(r2<=235**2);eligible=eroded_support(mask,4);r1=reference(pa[96:608,128:640],mask);r2=reference(pb[100:612,140:652],mask);true=np.array([[1.,0,128],[0,1.,96]]);true2=np.array([[1.03,.04,133.2],[-.03,.96,111.8]]);t1=jpeg85(pa)[0];t2=jpeg85(plate(warp768(b,m)))[0]
    wrong=true.copy();wrong[0,2]+=31
    return [('positive_exact',r1,t1,eligible,true,True),('positive_warped',r2,t2,eligible,true2,True),('positive_coarse',reference(pa[96:608,128:640],mask,True),t1,eligible,true,True),('negative_blank',np.full((512,512),90,dtype=np.uint8),np.full((768,768),18,dtype=np.uint8),eligible,true,False),('negative_unrelated',r1,jpeg85(plate(c))[0],eligible,true,False),('negative_wrong_pose',r1,t1,eligible,wrong,False),('negative_rotation180',r1,t1,eligible,np.array([[-1.,0,639],[0,-1.,607]]),False),('negative_periodic_ambiguity',reference(pp[96:608,128:640],mask),jpeg85(pp)[0],eligible,true,False)]
