"""Express a frozen new/reference fit and observations in the old primary frame."""
import numpy as np
from src.imaging.affine_frame_registration import apply
from src.imaging.local_frame_support import original_points
def reexpress(new_to_reference,reference_to_primary,reference_working_points,reference_original_size,reference_working_size):
    a=np.asarray(new_to_reference,dtype=float);b=np.asarray(reference_to_primary,dtype=float)
    if a.shape!=(2,3) or b.shape!=(2,3) or not np.isfinite(a).all() or not np.isfinite(b).all():raise ValueError('Finite affine matrices required')
    combined=(np.vstack([b,[0,0,1]])@np.vstack([a,[0,0,1]]))[:2];observed=apply(b,original_points(reference_working_points,reference_original_size,reference_working_size));return combined,observed
