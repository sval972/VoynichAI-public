"""Exact source-float rational geometry; no pigment or annotation-unit truth."""
from fractions import Fraction
import math

def number(v):
    if type(v) not in [int,float] or not math.isfinite(v):raise ValueError('Finite literal source coordinate required')
    return Fraction(v)

def classify(ring,width,height,rotation=0):
    if type(width) is not int or type(height) is not int or min(width,height)<1 or type(rotation) not in [int,float] or rotation!=0:raise ValueError('Positive exact frame and zero rotation required')
    if not isinstance(ring,list) or any(not isinstance(p,list) or len(p)!=2 for p in ring):raise ValueError('Literal two-coordinate ring required')
    points=[(number(p[0]),number(p[1])) for p in ring]
    if any(not 0<=x<=width or not 0<=y<=height for x,y in points):raise ValueError('Source ring outside declared positive frame')
    if len(points)!=5 or points[0]!=points[-1] or len(set(points[:-1]))!=4:return dict(status='NOT_EXACT_FOUR_CORNER_RECTANGLE_PATTERN',points_including_closure=len(points),no_repair_or_polygon_mask=True)
    xs=[p[0] for p in points[:-1]];ys=[p[1] for p in points[:-1]];x0,x1=min(xs),max(xs);y0,y1=min(ys),max(ys);corners={(x0,y0),(x0,y1),(x1,y0),(x1,y1)}
    if x0==x1 or y0==y1 or set(points[:-1])!=corners or any((a[0]==b[0])==(a[1]==b[1]) for a,b in zip(points,points[1:])):return dict(status='NOT_EXACT_FOUR_CORNER_RECTANGLE_PATTERN',points_including_closure=5,no_repair_or_polygon_mask=True)
    rect=[x0,Fraction(height)-y1,x1,Fraction(height)-y0];return dict(status='EXACT_SIMPLE_AXIS_ALIGNED_RECTANGLE',continuous_H_minus_y_rectangle=[str(v) for v in rect],containing_pixel_box=[math.floor(rect[0]),math.floor(rect[1]),math.ceil(rect[2]),math.ceil(rect[3])],source_float_rationals_preserved=True,no_irregular_polygon_boundary_to_restore=True,conditional_coordinate_model_not_character_or_ink_truth=True)

def pixel_membership(rectangle,point):
    if len(rectangle)!=4 or len(point)!=2 or any(type(v) is not int for v in point):raise ValueError('Exact rectangle and integer pixel corner required')
    x0,y0,x1,y1=map(Fraction,rectangle);x,y=point
    if not x0<x1 or not y0<y1:raise ValueError('Nondegenerate rectangle required')
    if x0<=x and y0<=y and x+1<=x1 and y+1<=y1:return 'FULL_PIXEL_CONTAINMENT'
    if max(Fraction(x),x0)<min(Fraction(x+1),x1) and max(Fraction(y),y0)<min(Fraction(y+1),y1):return 'PARTIAL_PIXEL_INTERSECTION'
    return 'OUTSIDE_NO_POSITIVE_AREA_INTERSECTION'
