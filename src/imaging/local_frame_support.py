"""Fixed local support diagnostics from frozen geometric-check correspondences."""
import numpy as np
from src.imaging.affine_frame_registration import apply

def original_points(points,original_size,working_size):
    p=np.asarray(points,dtype=np.float64);o=np.asarray(original_size,dtype=np.float64);w=np.asarray(working_size,dtype=np.float64)
    if p.ndim!=2 or p.shape[1]!=2 or o.shape!=(2,) or w.shape!=(2,) or not np.isfinite(p).all() or min(o)<=0 or min(w)<=0:raise ValueError('Finite positive coordinate frames required')
    return (p+.5)*(o/w)-.5

def compose_inverse(first,second):
    # first maps optical->primary; second annotation->primary.
    a=np.asarray(first,dtype=float);b=np.asarray(second,dtype=float)
    if a.shape!=(2,3) or b.shape!=(2,3) or not np.isfinite(a).all() or not np.isfinite(b).all():raise ValueError('Finite affine matrices required')
    return (np.linalg.inv(np.vstack([a,[0,0,1]]))@np.vstack([b,[0,0,1]]))[:2]

def local_support(source,target,checks,matrix,source_original,source_working,target_original,target_working,center,radius=250):
    a=original_points(source,source_original,source_working);b=original_points(target,target_original,target_working);indices=np.asarray(checks);c=np.asarray(center,dtype=float)
    if len(a)!=len(b) or indices.ndim!=1 or indices.dtype.kind not in 'iu' or len(set(indices.tolist()))!=len(indices) or np.any(indices<0) or np.any(indices>=len(a)) or c.shape!=(2,) or not np.isfinite(c).all() or type(radius) not in {int,float} or not np.isfinite(radius) or radius<=0:raise ValueError('Valid unique check indices/center/radius required')
    predicted=apply(matrix,a);rows=[]
    for i in indices.tolist():
        dx,dy=b[i]-c;distance=float(dx*dx+dy*dy)
        if distance<=radius*radius:
            residual=float(np.linalg.norm(predicted[i]-b[i]));quadrant=int(dx>=0)+2*int(dy>=0);rows.append(dict(match_index=i,observed_target_original=b[i].tolist(),source_original=a[i].tolist(),predicted_target_original=predicted[i].tolist(),distance_squared_to_center=distance,quadrant=quadrant,residual_target_original_pixels=residual))
    residuals=[r['residual_target_original_pixels'] for r in rows];median=float(np.median(residuals)) if rows else None;p95=float(np.quantile(residuals,.95)) if rows else None;maximum=max(residuals) if rows else None;quadrants=len({r['quadrant'] for r in rows});gates=dict(at_least8_check_pairs=len(rows)>=8,at_least3_quadrants=quadrants>=3,p95_at_most3=p95 is not None and p95<=3,max_at_most6=maximum is not None and maximum<=6)
    return dict(status='PASS_LOCAL_CONTEXT_LOCATION_SUPPORT' if all(gates.values()) else 'REFUSE_LOCAL_CONTEXT_LOCATION_SUPPORT',center_primary_original=c.tolist(),radius_primary_pixels=radius,selected_check_rows=rows,check_pairs=len(rows),quadrants=quadrants,median_primary_pixels=median,p95_primary_pixels=p95,max_primary_pixels=maximum,gates=gates,no_residual_based_point_exclusion=True,not_calibrated_uncertainty_or_pixelwise_ink_alignment=True)
