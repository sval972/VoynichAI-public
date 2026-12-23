"""Only invented pixels. No input file or image argument."""
from io import BytesIO
import math,colorsys,sys
from fractions import Fraction as F
from PIL import Image
import numpy as np

def count(rgb):
    if rgb.ndim!=3 or rgb.shape[2]!=3 or rgb.dtype!=np.uint8 or not rgb.size:raise ValueError
    r,g,b=rgb.astype(np.int32).transpose(2,0,1)
    d=b-np.minimum(r,g)
    return int(((b>=r)&(b>=g)&(b>=51)&(4*d>=b)&(6*(r-g)>=-5*d)&(3*(r-g)<d)).sum())

def independent(rgb):
    # Standard library full hue cycle and exact rational ratios.
    colors,n=np.unique(rgb.reshape((-1,3)),axis=0,return_counts=True)
    hits=0
    for color,m in zip(colors,n):
        h,s,v=colorsys.rgb_to_hsv(*(F(int(x),255) for x in color))
        # colorsys uses floating constants internally. Reconstruct hue from
        # max/min cases with rational arithmetic to audit endpoints.
        x,y,z=map(int,color)
        hi,lo=max(x,y,z),min(x,y,z)
        if hi==lo:continue
        a,b,c=(F(hi-j,hi-lo) for j in (x,y,z))
        angle=((c-b if x==hi else 2+a-c if y==hi else 4+b-a)*60)%360
        assert abs(float(angle)-360*h)<1e-9
        if 190<=angle<260 and s>=F(1,4) and v>=F(1,5):hits+=int(m)
    return hits

def measure(rgb):
    n=count(rgb)
    assert n==independent(rgb)
    return n,math.sqrt(n/rgb.shape[0]/rgb.shape[1])

def test():
    a=np.array([[(0,150,180),(0,151,180),(60,0,180),(59,0,180),(0,0,51),(0,0,50),
                 (150,150,200),(151,151,200),(255,255,255),(0,0,0),(70,70,70)]],dtype=np.uint8)
    for k,v in enumerate([1,0,0,1,1,0,1,0,0,0,0]):assert measure(a[:,k:k+1])[0]==v
    for bad in (a.astype(float),a[:,:,:2],a[:,:0]):
        try:count(bad)
        except ValueError:continue
        raise AssertionError
    measure(np.random.default_rng(126).integers(0,256,(64,64,3),dtype=np.uint8))
    for name,width,color in [('paint',32,(40,78,169)),('tiny',1,(40,78,169)),('small',4,(40,78,169)),
                             ('boundary',32,(0,150,180)),('faint',32,(157,161,196)),('ink',32,(35,37,41)),
                             ('shadow',32,(10,20,45)),('nonflower',32,(40,78,169))]:
        x=np.zeros((128,128,3),dtype=np.uint8)
        x[:]=[229,215,183]
        x[:16]=[196,208,227]
        assert measure(x)[0]==0
        x[47:47+width,47:47+width]=color
        raw=measure(x)
        buf=BytesIO()
        Image.fromarray(x).save(buf,'JPEG',quality=75,subsampling=2)
        im=Image.open(BytesIO(buf.getvalue()),formats=['JPEG'])
        assert im.mode=='RGB'
        jpeg=measure(np.asarray(im))
        print(name,width**2,raw[0],jpeg[0],round(jpeg[1]-raw[1],6))
        if name=='paint':assert raw[1]==.25
        if name=='tiny':assert raw[1]==1/128
if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode and len(sys.argv)==1
    test()
