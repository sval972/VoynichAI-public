"""Qualified scientific annotation display coordinates, not glyph extraction."""
from fractions import Fraction
from math import floor
import numpy as np

def display_points(points,box,scale):
    if type(scale) is not int or scale<=0:raise ValueError('Positive integer display scale required')
    if len(box)!=4 or any(type(v) is not int for v in box) or box[2]<=box[0] or box[3]<=box[1]:raise ValueError('Valid integer display rectangle required')
    result=[]
    for p in points:
        if type(p) not in (list,tuple) or len(p)!=2 or any(type(v) not in (str,int,Fraction) for v in p):raise ValueError('Exact rational point required')
        x,y=map(Fraction,p)
        if not(box[0]<=x<=box[2] and box[1]<=y<=box[3]):raise ValueError('Annotation point outside fixed context')
        result.append((floor((x-box[0])*scale+Fraction(1,2)),floor((y-box[1])*scale+Fraction(1,2))))
    if len(result)<3:raise ValueError('Candidate polygon requires at least three vertices')
    return result

def repeat_rgb(pixels,scale):
    if pixels.ndim!=3 or pixels.shape[2]!=3 or pixels.dtype!=np.uint8 or any(v<=0 for v in pixels.shape[:2]):raise ValueError('Nonempty uint8 RGB array required')
    if type(scale) is not int or scale<=0:raise ValueError('Positive integer repeat required')
    return np.repeat(np.repeat(pixels,scale,axis=0),scale,axis=1)
