"""Source-free masks prioritize a band without changing original pixels."""
import numpy as np,cv2
from tools.E441_synthetic_frames import texture
from tools.E446_partial_frames import annular_reference,invert_reference,warp768
from src.imaging.eligible_affine_registration import eroded_support

def cases():
    a=texture(452001,768);b=texture(452002,768);m=np.array([[1.03,.04,-15],[-.03,.96,20]],dtype=float);tile=texture(452004,64);periodic=np.tile(tile,(12,12))
    raw=[('positive_eligible1',annular_reference(a[96:608,128:640]),a,np.array([[1.,0,128],[0,1.,96]]),True),('positive_eligible2',annular_reference(b[100:612,140:652]),warp768(b,m),np.array([[1.03,.04,133.2],[-.03,.96,111.8]]),True),('negative_blank',np.zeros((512,512),dtype=np.uint8),np.full((768,768),128,dtype=np.uint8),None,False),('negative_unrelated',annular_reference(a[96:608,128:640]),texture(452003,768),None,False),('negative_repeating',annular_reference(periodic[96:608,128:640]),periodic,None,False)]
    y,x=np.indices((512,512));support=((x-255.5)**2+(y-255.5)**2>=165**2)&((x-255.5)**2+(y-255.5)**2<=235**2);source_mask=eroded_support(support,4)
    out=[]
    for name,source,target,true,pos in raw:
        nominal=(true if true is not None else np.array([[1.,0,128],[0,1.,96]])).copy();nominal[:,2]+=np.array([12,-14])
        projected=cv2.warpAffine(support.astype(np.uint8),nominal,(768,768),flags=cv2.INTER_NEAREST,borderMode=cv2.BORDER_CONSTANT,borderValue=0);target_mask=cv2.dilate(projected,np.ones((77,77),dtype=np.uint8)).astype(bool)
        out.append((name,invert_reference(source),target,source_mask,target_mask,true,pos))
    return out
