"""Geometry admission for a separately declared delivered-rendering plane."""
import math
def classify(canvas,delivered,info):
    if (len(canvas)!=2 or len(delivered)!=2 or any(type(v) is not int or v<=0 for v in list(canvas)+list(delivered))):raise ValueError('Positive integer geometry required')
    W,H=canvas;w,h=delivered
    if w>W or h>H:return dict(admitted=False,reason='UPSAMPLING_OR_LARGER_PLANE')
    if W>=H:scale=w/W;error=abs(h-H*scale)
    else:scale=h/H;error=abs(w-W*scale)
    if error>1:return dict(admitted=False,reason='ASPECT_RATIO_MISMATCH',scale=scale,rounding_error=error)
    iw=info.get('width');ih=info.get('height')
    if type(iw) is not int or type(ih) is not int or iw<=0 or ih<=0:return dict(admitted=False,reason='SERVICE_COORDINATES_UNKNOWN')
    coordinate_basis='CANVAS' if (iw,ih)==(W,H) else 'DELIVERED' if (iw,ih)==(w,h) else None
    if coordinate_basis is None:return dict(admitted=False,reason='SERVICE_COORDINATE_MISMATCH')
    limits={};records=[info]+[r for r in info.get('profile',[]) if isinstance(r,dict)] if isinstance(info.get('profile',[]),list) else [info]
    for name in ['maxWidth','maxHeight','maxArea']:
        values=[r[name] for r in records if name in r]
        if any(type(v) is not int or v<=0 for v in values):return dict(admitted=False,reason='INVALID_EXPLICIT_SERVICE_LIMIT')
        if values:limits[name]=min(values)
    if (w>limits.get('maxWidth',w) or h>limits.get('maxHeight',h) or w*h>limits.get('maxArea',w*h)):
        return dict(admitted=False,reason='EXPLICIT_SERVICE_LIMIT_CONTRADICTION',limits=limits)
    # A declared cap need not be attained for qualitative source readiness.
    declared=bool(limits)
    return dict(admitted=True,reason='TRACEABLE_ASPECT_COMPATIBLE_DELIVERED_PLANE',scale=scale,rounding_error=error,coordinate_basis=coordinate_basis,limits=limits,publisher_maximum='DECLARED_LIMITS_RETAINED' if declared else 'NOT_ESTABLISHED',not_original_pixel_identity=True,qualitative_readiness_only=True)
