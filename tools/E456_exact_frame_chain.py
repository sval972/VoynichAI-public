"""Exact arithmetic on estimated coefficients, not exact physical geometry."""
from fractions import Fraction as F
from tools.E443_fixed_projection import number

def matrix(rows):
    if len(rows)!=2 or any(len(r)!=3 for r in rows):raise ValueError('Two-by-three finite exact representation required')
    return [[number(v) for v in r] for r in rows]

def compose(after,before):
    a=matrix(after);b=matrix(before)
    return [[a[r][0]*b[0][0]+a[r][1]*b[1][0],a[r][0]*b[0][1]+a[r][1]*b[1][1],a[r][0]*b[0][2]+a[r][1]*b[1][2]+a[r][2]] for r in [0,1]]

def inverse(rows):
    m=matrix(rows);a,b,tx=m[0];c,d,ty=m[1];det=a*d-b*c
    if not det:raise ValueError('Singular affine')
    return [[d/det,-b/det,(b*ty-d*tx)/det],[-c/det,a/det,(c*tx-a*ty)/det]]
