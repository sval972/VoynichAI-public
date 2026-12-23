"""Exact published-coordinate envelope; uses qualified display-box arithmetic."""
from fractions import Fraction as F
from src.imaging.annotation_geometry import display_box,contained
def coordinate(v):
    if type(v) is int or isinstance(v,F):return F(v)
    raise ValueError('Parse JSON decimals directly as Fraction; no float coercion')
def envelope(region):
    pts=region.get('points') or []
    if pts:
        if any(not isinstance(p,(list,tuple)) or len(p)!=2 for p in pts):raise ValueError('invalid point pair')
        x=[coordinate(p[0]) for p in pts];y=[coordinate(p[1]) for p in pts];box=(min(x),min(y),max(x),max(y))
    elif region.get('shape')=='ring':
        cx,cy,rx,ry=[coordinate(region[k]) for k in ['cx','cy','rxOuter','ryOuter']]
        if rx<=0 or ry<=0:raise ValueError('nonpositive ring outer radius')
        box=(cx-rx,cy-ry,cx+rx,cy+ry)
    else:raise ValueError('unsupported/missing source envelope')
    if box[2]<=box[0] or box[3]<=box[1]:raise ValueError('nonpositive envelope')
    return box
def crop_plan(region,size):
    box=envelope(region);expanded=(box[0]-39,box[1]-39,box[2]+39,box[3]+39);display=display_box(expanded,size)
    return dict(region_id=region['id'],source_envelope_fraction=[str(v) for v in box],source_envelope_contained=contained(box,size),expanded_fraction=[str(v) for v in expanded],padding=39,**display)
