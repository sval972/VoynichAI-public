"""Exact application of estimated decimal coefficients; physical error remains unknown."""
from fractions import Fraction as F
from src.imaging.annotation_geometry import display_box,contained
def number(v):
    if type(v) not in (F,int,str):raise ValueError('Exact finite coefficient/coordinate required')
    try:return F(v)
    except (ValueError,ZeroDivisionError):raise ValueError('Invalid rational')
def edge_matrix(center):
    if len(center)!=2 or any(len(r)!=3 for r in center):raise ValueError('Two-by-three center matrix required')
    a=[[number(v) for v in r] for r in center]
    return [[a[0][0],a[0][1],a[0][2]+F(1,2)-(a[0][0]+a[0][1])/2],[a[1][0],a[1][1],a[1][2]+F(1,2)-(a[1][0]+a[1][1])/2]]
def project(points,matrix):
    if len(matrix)!=2 or any(len(r)!=3 for r in matrix):raise ValueError('Affine matrix required')
    m=[[number(v) for v in r] for r in matrix];out=[]
    for p in points:
        if len(p)!=2:raise ValueError('Coordinate pair required')
        x,y=map(number,p);out.append((m[0][0]*x+m[0][1]*y+m[0][2],m[1][0]*x+m[1][1]*y+m[1][2]))
    if not out:raise ValueError('Nonempty point sequence required')
    return out
def context_plan(box,center,size):
    if len(box)!=4 or any(type(v) is not int for v in box) or box[2]<=box[0] or box[3]<=box[1]:raise ValueError('Valid fixed integer source crop required')
    x0,y0,x1,y1=box;p=project([[x0,y0],[x1,y0],[x1,y1],[x0,y1]],edge_matrix(center));bounds=(min(q[0] for q in p),min(q[1] for q in p),max(q[0] for q in p),max(q[1] for q in p))
    return dict(source_context_box=box,projected_edge_corners_fraction=[[str(v) for v in q] for q in p],projected_edge_envelope_fraction=[str(v) for v in bounds],projected_context_contained=contained(bounds,size),**display_box(bounds,size))
