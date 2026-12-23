import numpy as np
from src.imaging.affine_frame_registration import resized_frame_matrix
def working_pose(original,source_original,source_working,target_original,target_working,target_origin):
    m=np.asarray(original,dtype=float)
    if m.shape!=(2,3) or not np.isfinite(m).all():raise ValueError('Finite affine required')
    m=m.copy();m[:,2]-=np.asarray(target_origin);hom=np.vstack([m,[0,0,1]])
    return (resized_frame_matrix(target_original,target_working)@hom@np.linalg.inv(resized_frame_matrix(source_original,source_working)))[:2]
