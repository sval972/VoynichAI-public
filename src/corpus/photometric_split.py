"""Fixed exact two-class intensity split, with no spatial labels or hints."""
from fractions import Fraction

def dimensions(gray):
    h=len(gray);w=len(gray[0]) if h else 0
    if any(len(row)!=w for row in gray):raise ValueError('Ragged image')
    if any(type(v) is not int or not 0<=v<=255 for row in gray for v in row):raise ValueError('Expected integer L')
    return w,h

def select_threshold(gray):
    w,h=dimensions(gray);hist=[0]*256
    for row in gray:
        for v in row:hist[v]+=1
    n=w*h;total=sum(v*c for v,c in enumerate(hist));count=low_sum=0;best=None;chosen=None
    for t in range(1,256):
        count+=hist[t-1];low_sum+=(t-1)*hist[t-1]
        if not 0<count<n:continue
        score=Fraction((n*low_sum-count*total)**2,count*(n-count))
        if best is None or score>best:best=score;chosen=t
    return dict(ready=chosen is not None,threshold=chosen,
                reason=None if chosen is not None else 'NOT_READY_NO_CONTRAST',
                exact_score=None if best is None else [best.numerator,best.denominator])

def transform(gray,condition):
    w,h=dimensions(gray)
    if condition not in ['I0','I1','I2','I3','I4','C0','C1']:raise ValueError('Unknown fixed condition')
    if condition=='C0':return [[160]*w for _ in range(h)]
    if condition=='C1':
        if h<=20 or not w:raise ValueError('Neighbor control requires positive width and height>20')
        out=[[255]*(2*w+20) for _ in range(h)]
        for y,row in enumerate(gray):out[y][:w]=row[:]
        for y in range(10,h-10):out[y][w+10:2*w+10]=[0]*w
        return out
    if condition=='I4' and h<2:raise ValueError('Gradient needs height>=2')
    def value(v,y):
        if condition=='I0':return v
        if condition=='I1':return v//2+32
        if condition=='I2':return v//4+160
        if condition=='I3':return v//2+120
        return v//2+32+(64*y)//(h-1)
    return [[value(v,y) for v in row] for y,row in enumerate(gray)]
