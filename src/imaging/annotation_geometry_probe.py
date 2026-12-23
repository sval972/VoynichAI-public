"""Finite ring syntax and candidate ranges; never certify a pixel frame."""
import json,math

def inspect_geometry(raw,rotation,width,height):
    result=dict(status='REFUSED_GEOMETRY',reason=None,bbox=None,candidate_ranges=[],not_coordinate_frame_verification=True)
    try:
        if type(raw) is not str or type(width) is not int or type(height) is not int or min(width,height)<=0:raise ValueError('INPUT')
        obj=json.loads(raw);shape=obj.get('geometry') if type(obj) is dict and obj.get('type')=='Feature' else obj
        if type(shape) is not dict or shape.get('type')!='Polygon':raise ValueError('UNSUPPORTED_TYPE')
        rings=shape.get('coordinates')
        if type(rings) is not list or len(rings)!=1:raise ValueError('UNSUPPORTED_RING_COUNT')
        ring=rings[0]
        if type(ring) is not list or len(ring)<4:raise ValueError('RING_SIZE')
        if any(type(p) is not list or len(p)!=2 or any(type(x) not in [int,float] or not math.isfinite(x) for x in p) for p in ring):raise ValueError('NONFINITE_OR_UNSUPPORTED_COORDINATE')
        if ring[0]!=ring[-1]:raise ValueError('OPEN_RING')
        if type(rotation) not in [str,int,float] or isinstance(rotation,bool):raise ValueError('ROTATION')
        angle=float(rotation)
        if not math.isfinite(angle):raise ValueError('ROTATION')
        xs=[p[0] for p in ring];ys=[p[1] for p in ring];box=[min(xs),min(ys),max(xs),max(ys)];x0,y0,x1,y1=box
        if not x0<x1 or not y0<y1:raise ValueError('DEGENERATE_BOUNDS')
        ranges=[]
        if 0<=x0<x1<=width and 0<=y0<y1<=height:ranges.append('DECLARED_POSITIVE_XY_RECTANGLE')
        if 0<=x0<x1<=width and -height<=y0<y1<=0:ranges.append('DECLARED_NEGATIVE_Y_RECTANGLE')
        if 0<=x0<x1<=1 and 0<=y0<y1<=1:ranges.append('UNIT_SQUARE_RECTANGLE')
        return dict(result,status='FINITE_CLOSED_RING_CANDIDATE',reason=None,bbox=box,candidate_ranges=ranges,rotation_numeric=angle,vertices_including_closure=len(ring),not_polygon_validity_or_primitive_glyph_truth=True)
    except (ValueError,TypeError,KeyError,OverflowError,AttributeError) as e:return dict(result,reason=str(e))
