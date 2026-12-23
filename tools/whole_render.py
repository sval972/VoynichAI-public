"""Fresh artificial pages. Keys and isolated row masks never go to the finder."""
from random import Random
import numpy as np
H,W=384,768
KINDS=('clean','tilt','repeat','damage','null','length')

def body(r):
    return (r.randint(5,9),r.randint(7,11),r.randrange(4),r.randrange(4),r.randrange(3),r.randint(-1,1))

def paint(sheet,x,y,t,r,over):
    width,height,form,rise,fall,dy=t
    z=y+dy
    a=z-height//2
    b=a+height
    # Closed or open bodies, horizontal cross strokes and a slant.
    sheet[a:b,x:x+2]=True
    sheet[a+(form==1)*3:b,x+width-2:x+width]=True
    if form!=1:sheet[a:a+2,x:x+width]=True
    if form!=2:sheet[b-2:b,x:x+width]=True
    sheet[z:z+1+(form==3),x:x+width]=True
    if form==2:
        for i in range(width):sheet[a+i*height//width,x+i]=True
    if rise==1:
        m=r.randint(16,26) if over else r.randint(2,7)
        sheet[a-m:a+1,x:x+2]=True
        sheet[a-m:a-m+2,x-3:x+4]=True
    if fall==1:
        m=r.randint(15,25) if over else r.randint(1,6)
        sheet[b-1:b+m,x+width-2:x+width]=True
        sheet[b+m-2:b+m,x+width-4:x+width+2]=True

def page(kind,j,phase='challenge'):
    assert kind in KINDS and (phase=='challenge' or kind=='clean')
    def rng(part):return Random(f'rowlab/20261221/{phase}/{kind}/{j}/{part}')
    a=rng('order')
    n=a.randint(5,9)
    hi,lo=a.sample(range(n),2)
    stress=('remove' if j<40 else 'insert' if j<80 else 'both') if kind=='damage' else None
    lost=a.choice([hi,lo]) if stress in ('remove','both') else None
    extra=a.randrange(1,n) if stress in ('insert','both') else None
    pitch=a.randint(28,32)
    y0=192-((n-1+int(extra!=None))*pitch)//2+a.randint(-4,4)
    slope=rng('slope').choice([-1,1])*rng('size').randint(21,54) if kind=='tilt' else 0
    tracks=[y0+(i+int(extra!=None and i>=extra))*pitch+a.randint(-1,1) for i in range(n)]
    canvas=np.zeros((H,W),bool)
    key=dict(hi=hi,lo=lo,stress=stress,lost=lost,tracks=tracks,slope=slope,latent=[],oracle=[])
    for i,z in enumerate(tracks+([y0+extra*pitch] if extra!=None else [])):
        width=46 if kind=='length' and i==hi else 36
        true=5+int(i==hi and kind not in ('null','length')) if i in (hi,lo) else rng(f'distract{i}').randint(3,8)
        marked=set(rng(f'stock{i}').sample(range(width-1),true))
        r=rng(f'width{i}')
        intervals=[r.randint(6,10) if r.random() < (.85 if k in marked else .04) else r.randint(0,3) for k in range(width-1)]
        t=rng(f'art{i}')
        templates=[body(t) for _ in range(3)]
        x=t.randint(70,111)
        layer=np.zeros_like(canvas)
        for k in range(width):
            b=templates[k%3] if kind=='repeat' else body(t)
            paint(layer,x,z,b,t,kind=='tilt')
            x+=b[0]
            if k<width-1:
                gap=intervals[k]
                if kind=='repeat' and t.random()<.28:layer[z:z+1,x-1:x+gap+1]=True
                x+=gap
        assert x<W-30 and z>=34 and z<H-34
        if i<n:
            key['latent'].append(intervals)
            occupied=layer[z-4:z+5].any(axis=0)
            key['oracle'].append([len(x) for x in ''.join('1' if o else '0' for o in occupied).strip('0').split('1') if x])
        if i!=lost:canvas|=layer
    # Positive offset is downward. No interpolated image content or embedded labels.
    yy,xx=np.nonzero(canvas)
    yy+=np.rint((xx-W//2)*slope/1000).astype(int)
    assert min(yy)>=0 and max(yy)<H
    gray=np.full((H,W),rng('page').randint(209,248),np.uint8)
    gray[yy,xx]=rng('ink').randint(12,85)
    return gray.tobytes(),key
