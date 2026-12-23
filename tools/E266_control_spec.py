from fractions import Fraction as F
from itertools import product

BOOK={'a':['x','xx'],'b':['y','xy'],'aa':['xx','x'],'ab':['xy','yx'],'ba':['yx','xy'],'bb':['yy','y']}
A={'^':{'a':F(3,5),'b':F(1,5),'$':F(1,5)},'a':{'a':F(1,5),'b':F(3,5),'$':F(1,5)},'b':{'a':F(2,5),'b':F(2,5),'$':F(1,5)}}
B={'^':{'a':F(1,5),'b':F(3,5),'$':F(1,5)},'a':{'a':F(3,5),'b':F(1,5),'$':F(1,5)},'b':{'a':F(1,5),'b':F(3,5),'$':F(1,5)}}
swap={'a':'b','b':'a','^':'^','$':'$'}
RENAMED_A={swap[c]:{swap[x]:p for x,p in row.items()} for c,row in A.items()}
PROFILES={'A':A,'B':B,'RENAMED_A':RENAMED_A}
KEYS=(('a','b'),('b','a'))
RHOS=(F(1,4),F(1,2),F(3,4))
OBSERVATIONS=tuple(''.join(s) for size in range(5) for s in product('xy',repeat=size))
DUP_ROWS={ctx:{'a':F(1,2),'b':F(3,10),'$':F(1,5)} for ctx in ('^','a','b')}
DUP_BOOK={'a':['xx','xx'],'b':['xx'],'aa':['y'],'ab':['y'],'ba':['y'],'bb':['y']}

def encode(value):
    if isinstance(value,F):return [value.numerator,value.denominator]
    if isinstance(value,dict):return {str(k):encode(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return [encode(v) for v in value]
    return value
