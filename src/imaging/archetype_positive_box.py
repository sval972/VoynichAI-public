"""Restricted 2.7-derived positive/unrotated candidate; no raster validation."""
import math

def candidate_pixel_box(box,width,height,rotation=0):
    if type(width) is not int or type(height) is not int or min(width,height)<=0 or not isinstance(box,(list,tuple)) or len(box)!=4 or any(type(x) not in [int,float] or not math.isfinite(x) for x in box):raise ValueError('FINITE_BOX_AND_INTEGER_DIMENSIONS_REQUIRED')
    if type(rotation) not in [int,float] or not math.isfinite(rotation) or rotation!=0:raise ValueError('ONLY_ZERO_ROTATION_SUPPORTED')
    x0,y0,x1,y1=box
    if not 0<=x0<x1<=width or not 0<=y0<y1<=height:raise ValueError('POSITIVE_IN_FRAME_BOX_REQUIRED')
    top=[x0,height-y1,x1,height-y0];pixels=[math.floor(top[0]),math.floor(top[1]),math.ceil(top[2]),math.ceil(top[3])]
    if not 0<=pixels[0]<pixels[2]<=width or not 0<=pixels[1]<pixels[3]<=height:raise ValueError('CONTAINING_PIXEL_DOMAIN_REFUSED')
    return dict(continuous_top_bbox=top,containing_pixel_box=pixels,convention='HALF_OPEN_CONTAINING_FLOOR_CEIL',source_version='ARCHETYPE_2_7_POSITIVE_UNROTATED_CANDIDATE',raster_identity_and_frame_unverified=True,no_clip_scale_or_rotation=True)
