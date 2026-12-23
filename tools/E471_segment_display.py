from fractions import Fraction as F
from math import floor
from tools.E443_fixed_projection import number
def segment(points,box,scale):
    if len(points)!=2 or len(box)!=4 or any(type(v) is not int for v in box) or type(scale) is not int or scale<=0 or box[2]<=box[0] or box[3]<=box[1]:raise ValueError('Two points/positive integer rectangle and scale required')
    output=[]
    for pair in points:
        if len(pair)!=2:raise ValueError('Coordinate pair required')
        x,y=map(number,pair)
        if not(box[0]<=x<=box[2] and box[1]<=y<=box[3]):raise ValueError('Segment point outside fixed crop')
        output.append((floor((x-box[0])*scale+F(1,2)),floor((y-box[1])*scale+F(1,2))))
    return output
