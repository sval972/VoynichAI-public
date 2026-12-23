"""Fixed nominal reference support; these masks are not handwriting labels."""
import math
import numpy as np,cv2
from src.imaging.feature_support_coverage import original_points,membership
from src.imaging.eligible_affine_registration import eroded_support

def grid(size):
    w,h=size
    if type(w) is not int or type(h) is not int or min(w,h)<=0:raise ValueError('Positive integer working dimensions required')
    y,x=np.indices((h,w));return np.column_stack([x.ravel(),y.ravel()])

def build_masks(reference_support,source_working,target_working,target_box,nominal_center_matrix,margin=200):
    if reference_support.dtype!=bool or reference_support.ndim!=2 or type(margin) is not int or margin<0:raise ValueError('Boolean support/nonnegative margin required')
    if len(target_box)!=4 or any(type(v) is not int for v in target_box) or target_box[2]<=target_box[0] or target_box[3]<=target_box[1]:raise ValueError('Valid original target box required')
    nominal=np.asarray(nominal_center_matrix,dtype=float)
    if nominal.shape!=(2,3) or not np.isfinite(nominal).all() or abs(np.linalg.det(nominal[:,:2]))<1e-15:raise ValueError('Invertible nominal affine required')
    source_size=(reference_support.shape[1],reference_support.shape[0]);p=original_points(grid(source_working),source_size,source_working);raw_source=membership(p,reference_support)[0].reshape(source_working[1],source_working[0]);source_mask=eroded_support(raw_source,4)
    target_size=(target_box[2]-target_box[0],target_box[3]-target_box[1]);q=original_points(grid(target_working),target_size,target_working,target_box[:2]);inverse=np.linalg.inv(np.vstack([nominal,[0,0,1]]));r=q@inverse[:2,:2].T+inverse[:2,2];raw_target=membership(r,reference_support)[0].reshape(target_working[1],target_working[0]);rx=math.ceil(margin*target_working[0]/target_size[0]);ry=math.ceil(margin*target_working[1]/target_size[1]);target_mask=cv2.dilate(raw_target.astype(np.uint8),np.ones((2*ry+1,2*rx+1),dtype=np.uint8),borderType=cv2.BORDER_CONSTANT,borderValue=0).astype(bool)
    return dict(source_raw_support=raw_source,target_raw_nominal_support=raw_target,source_mask=source_mask,target_mask=target_mask),dict(source_erosion_radius_working=4,target_dilation_radius_working=[rx,ry],target_margin_original_pixels=margin,nominal_mask_not_physical_annotation=True)
