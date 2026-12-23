"""Deterministic source-free textures and independent Pillow planted warp."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
def texture(seed,size=512):
    rng=np.random.Generator(np.random.PCG64(seed));a=np.clip(128+rng.normal(0,38,(size,size)),0,255).astype(np.uint8);im=Image.fromarray(a).filter(ImageFilter.GaussianBlur(.8));d=ImageDraw.Draw(im)
    for i in range(250):
        x,y=rng.integers(0,size-25,2).tolist();w,h=rng.integers(4,24,2).tolist();color=int(rng.integers(0,256));d.rectangle([x,y,x+w,y+h],outline=color,width=2) if i%2 else d.ellipse([x,y,x+w,y+h],outline=color,width=2)
    return np.asarray(im).copy()
def warp(source,matrix):
    a,b,tx=matrix[0];c,d,ty=matrix[1];det=a*d-b*c
    # Caller matrix maps integer pixel-center coordinates. Pillow transforms pixel-edge coordinates.
    tx=tx+.5-.5*(a+b);ty=ty+.5-.5*(c+d)
    coeff=(d/det,-b/det,(b*ty-d*tx)/det,-c/det,a/det,(c*tx-a*ty)/det)
    return np.asarray(Image.fromarray(source).transform((512,512),Image.Transform.AFFINE,coeff,resample=Image.Resampling.BILINEAR,fillcolor=128)).copy()
def cases():
    a=texture(441001);b=texture(441002);m1=np.array([[1.035,.03,8],[-.02,.97,12]],dtype=float);m2=np.array([[.92,-.08,30],[.05,1.04,-20]],dtype=float);blank=np.full((512,512),128,dtype=np.uint8);tile=texture(441004,64);periodic=np.tile(tile,(8,8))
    return [('positive_affine1',a,warp(a,m1),m1,True),('positive_affine2',b,warp(b,m2),m2,True),('negative_blank',blank,blank,None,False),('negative_unrelated',a,texture(441003),None,False),('negative_repeating',periodic,np.roll(periodic,16,axis=0),None,False)]
